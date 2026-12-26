#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset CFLAGS CPPFLAGS LDFLAGS MAKEFLAGS CPMSIM_ROM_START CPMSIM_STACK_TRACE CPMSIM_WRITABLE
exec python3 - "$@" 3<&0 <<'PY'
from pathlib import Path
import fcntl, os, platform, shutil, subprocess, sys
import argparse, re, stat
parser = argparse.ArgumentParser(prog='Start.command')
parser.add_argument('profile', choices=['62','63','mms'], nargs='?', help='session override (new kits default to 63K MMS, existing ordinary 63K disks keep their default)')
mode = parser.add_mutually_exclusive_group()
mode.add_argument('--create', metavar='NAME', help='create a blank writable IBM 3740 image (.DSK by default, .IMG or .RAW)')
mode.add_argument('--write', metavar='FILE', help='permit writes to one existing .DSK, .IMG or .RAW file')
args = parser.parse_args()
name = args.create if args.create is not None else args.write
if name is not None:
    name = name.upper()
    if args.create and '.' not in name:
        name += '.DSK'
    if not re.fullmatch(r'[A-Z0-9_-]{1,8}\.(DSK|IMG|RAW)',name):
        parser.error('Use a short .DSK, .IMG or .RAW filename without a path.')
root = Path.cwd()
sim = root/'runtime/cpmsim/cpmsim'
lock = open('.session','a')
try:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit('Close the running Banked session first.')
os.set_inheritable(lock.fileno(),True)
if not sim.exists():
    stage = sim.parent/'stage'
    stage.mkdir(exist_ok=True)
    subprocess.run(['make','-j4','CC=cc','INFOPANEL=NO','WANT_SDL=NO','MODE=RELEASE',
                    'DEBUG=','ROM_QUALIFY=NO','SIM=../stage/cpmsim','all'],cwd=sim.parent/'srcsim',check=True)
    if platform.system()=='Darwin':
        subprocess.run(['codesign','--force','--sign','-',stage/'cpmsim'],check=True)
    (stage/'cpmsim').replace(sim)
# Choose once under the session lock, before an override can create state/63.
# Pre-update launchers always opened 63 when both disks existed.
state = root/'state'
state.mkdir(exist_ok=True)
choice = state/'default-profile'
if choice.is_symlink() or (choice.exists() and not choice.is_file()):
    sys.exit('Check the default profile file: '+str(choice))
if not choice.exists():
    default = '63' if (state/'63').exists() else 'mms'
    with choice.open('x', encoding='ascii') as stream:
        print(default, file=stream)
default = choice.read_bytes().strip()
if default not in (b'63', b'mms'):
    sys.exit('Invalid default profile in '+str(choice)+' (expected 63 or mms)')
profile = args.profile or default.decode('ascii')
work = state/profile
label = {'mms':'63K MMS', '63':'ordinary 63K', '62':'62K fallback'}[profile]
print(f'cpmsim: {label} (state/{profile})', flush=True)
disk = work/'disks/drivea.dsk'
(work/'disks/images').mkdir(parents=True,exist_ok=True)
factory = root/'factory'/profile/'drivea.dsk'
if not disk.exists() and not disk.is_symlink():
    temp = disk.with_suffix('.tmp')
    shutil.copyfile(factory,temp)
    temp.replace(disk)
if disk.is_symlink() or not disk.is_file() or disk.stat().st_size != factory.stat().st_size:
    sys.exit('Check the working disk before restarting: '+str(disk))
if name:
    images = work/'disks/images'
    target = images/name
    if images.is_symlink():
        sys.exit('Use a local images directory.')
    if args.create:
        try:
            with target.open('xb') as stream:
                stream.write(bytes([0xe5]) * (77*26*128))
        except FileExistsError:
            sys.exit('Image already exists. Choose another name or use --write '+name)
    if not target.exists() or not stat.S_ISREG(target.lstat().st_mode) or target.lstat().st_nlink != 1:
        sys.exit('Expected an existing regular image without links: '+str(target))
    os.environ['CPMSIM_WRITABLE'] = name
    print('Writable image for this session:',target,flush=True)
    if args.create:
        print('For a factory IBM3740 drive, enter MOUNT B: '+name,flush=True)
os.chdir(work)
os.dup2(3,0)
os.close(3)
os.execl(sim,'cpmsim')
PY
