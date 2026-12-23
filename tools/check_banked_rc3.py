"""RC3 extension policy on extracted cpmsim and standalone RomWBW images."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_banked_rc2 import trial
from check_banked_tpa import HIGH, LOW
from check_banked_usb import FULL, SIZE, boot, check, ide_header, library

EXTENSIONS = ('DSK', 'IMG', 'RAW')


def cpmsim(folder, profile):
    images = folder/'state'/profile/'disks/images'
    images.mkdir(parents=True)
    for bad in ('WORK', 'WORK.BIN', 'WORK.DSKX'):
        (images/bad).write_bytes(bytes([229])*FULL)
    for ext in EXTENSIONS:
        name = 'WORK.'+ext
        arg = 'WORK' if ext == 'DSK' else name
        trial(folder, profile, ['--create', arg.lower()], [
            ('mount b: work', 'Mount refused'),
            ('mount b: work.bin', 'Mount refused'),
            ('mount b: work.dskx', 'Mount refused'),
            ('mount b: '+name.lower(), 'mounted read/write'),
            ('config /show', re.escape(name)+' +R/W'),
            ('pip b:'+ext+'.txt=a:banked.txt', ''),
            ('dir b:', ext+' +TXT'),
            ('mount b: /u', 'offline'),
            ('mount b: '+name+' /ro', 'mounted read-only'),
            ('pip b:deny.txt=a:banked.txt', 'DESTINATION DRIVE IS R/O')])
        check((images/name).stat().st_size == FULL, 'creation size')
    for ext in EXTENSIONS:
        name = 'WORK.'+ext
        trial(folder, profile, ['--write', name], [
            ('mount b: '+name,'mounted read/write'),
            ('dir b:', ext+' +TXT'),
            ('type b:'+ext+'.txt','BetterCP/M Banked'),
            ('mount c: WORK.'+('DSK' if ext!='DSK' else 'IMG'),'mounted read-only')])
    for mode, value in [('--create','WORK'),('--create','BAD.BIN'),('--write','WORK')]:
        r = subprocess.run(['sh','Start.command',profile,mode,value],cwd=folder,
                           capture_output=True,timeout=10)
        check(r.returncode != 0, 'unexpected launcher success')
    print('PASS cpmsim',profile,flush=True)


def romwbw(folder, lab, archive, bits, profile):
    with ZipFile(archive) as z, z.open(archive.stem+'/Banked-Boot.img') as src:
        with (folder/'session.ide').open('xb') as dest:
            dest.write(ide_header(bytes(SIZE),16))
            dest.write(src.read())
    usb = folder/'usb.img'
    path = 'usb0:/'
    if bits == 32:
        seed = folder/'seed'
        seed.mkdir()
        (seed/'SEED.DSK').write_bytes(bytes([229])*FULL)
        library(folder, seed, usb)
        path += 'sigm/'
    else:
        sectors = 4096 if bits == 12 else 32768
        with usb.open('xb') as f:
            f.truncate(sectors*512)
        subprocess.run(['/sbin/newfs_msdos','-F',str(bits),'-c','1','-S','512',
                        '-s',str(sectors),'-h','4','-u','16','-o','0',usb],check=True)
    create = 'dup /create e: '+path
    mount = 'mount e: '+path
    actions = [('config /set e host ibm3740','Drive changed'),
               (create+'work /full','Image created'),
               (mount+'work','Specify .DSK'),
               (create+'work.dsk','Name already exists'),
               (create+'work.img','Image created'),
               (create+'work.raw','Image created'),
               (create+'work.bin','DUP /CREATE'),
               (mount+'work.rawx','Specify .DSK'),
               ('mount /dir '+path, [(r'WORK\.'+ext+' +256256','') for ext in EXTENSIONS])]
    for ext in EXTENSIONS:
        actions.extend([(mount+'work.'+ext.lower(),'mounted read/write'),
                        ('config /show',r'WORK\.'+ext+' +R/W'),
                        ('dir e:', '241K FREE'),
                        ('pip e:'+ext+'.txt=a:banked.txt',''),
                        ('mount e: /u','offline')])
    for ext in EXTENSIONS:
        actions.extend([(mount+'work.'+ext.lower(),'mounted read/write'),
                        ('dir e:',ext+' +TXT'),('mount e: /u','offline')])
    boot(folder,lab,usb,actions,selector=HIGH if profile=='63' else LOW,timeout=120)
    print('PASS RomWBW',bits,profile,flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives',type=Path)
    parser.add_argument('--lab', type=Path, help='RomWBW emulator and ROM, otherwise test cpmsim')
    parser.add_argument('--bits', type=int, choices=(12,16,32), default=12)
    parser.add_argument('--profile', choices=('62','63'))
    args = parser.parse_args()
    for profile in ([args.profile] if args.profile else ['63','62']):
        with TemporaryDirectory() as tmp:
            if args.lab:
                archive, = args.archives.glob('*-Standalone.zip')
                romwbw(Path(tmp),args.lab.resolve(),archive,args.bits,profile)
            else:
                archive, = args.archives.glob('*-cpmsim.zip')
                subprocess.run(['unzip','-q',archive.resolve(),'-d',tmp],check=True)
                cpmsim(Path(tmp)/archive.stem,profile)
