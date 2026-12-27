"""Check CP/M cold-start files and live helper read recovery on disposable copies."""
import argparse
import os
import time
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from binascii import crc_hqx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from check_banked_hbios_62k import Terminal, PROMPT
from romwbw_media import DISKDEFS

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('image',type=Path)
p.add_argument('emulator',type=Path)
p.add_argument('k',type=int,choices=(62,63))
p.add_argument('--rom', type=Path, help='use the matching Banked-USB.ide with its IDE header')
args = p.parse_args()
timeout = 240 if args.rom else 15
offset = 0x9b80
if args.rom:
    offset += 1024 + (120*512 if args.k == 62 else 0)
if not __debug__:
    p.error('run with assertions enabled')
sim = args.emulator.resolve()
edge = 'PASS 64512 through FCFFh' if args.k==63 else '62 KiB COM passed'
for mode in ['helper','missing'] if args.k==63 and not args.rom else ['helper']:
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w/'disks/images').mkdir(parents=True)
        (w/'diskdefs').write_text(DISKDEFS)
        disk = w/'disks/drivea.dsk'
        shutil.copyfile(args.image,disk)
        if mode=='missing':
            subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw',disk,'0:MMSINIT.COM'],
                           cwd=w,check=True)
        command = [str(sim)]
        if args.rom:
            command.extend(['-b','-a','-f','-r',str(args.rom.resolve()),'-i',str(disk)])
        t=Terminal(sim,w,command=command)
        try:
            def send(line,mark):
                t.type_command(line)
                t.expect(mark,timeout)
                t.expect(PROMPT,timeout)
            if args.rom:
                t.expect(r'Boot \[H=Help\]:',timeout)
                time.sleep(.8)
                os.write(t.master,b'2')
                time.sleep(.5)
                os.write(t.master,b'\r')
                t.expect('Enter = auto',timeout)
                os.write(t.master,b'6' if args.k==62 else b'\r')
                t.expect('62K / manual' if args.k==62 else '63K / qualified RCZ80',timeout)
            t.expect(PROMPT,timeout)
            if mode=='missing':
                send('stat mem','MMS unavailable')
                assert b'MMSINIT' in t.data
            send('rsx load shell','RSX updated')
            if mode=='helper':
                t.type_command('menu')
                t.expect('P pause, X exit',timeout)
                os.write(t.master,b'p')
                t.expect(PROMPT,timeout)
                print('Paused',args.k,flush=True)
                with disk.open('r+b',buffering=0) as f:
                    f.seek(offset)
                    data = f.read(512)
                    assert crc_hqx(data,65535)==0
                    f.seek(offset+500)
                    f.write(bytes([data[500]^1]))
                    start = len(t.data)
                    send('ver /v','SH IO')
                    assert b'TPA available:' not in t.data[start:], 'COM ran despite helper failure'
                    f.seek(offset)
                    f.write(data)
                send('wake','Shell request refused')
                print('Stale return refused',args.k,flush=True)
            send('max62' if args.rom and args.k==62 else 'big',edge)
            send('rsx unload shll','RSX updated')
            print('PASS',mode,args.k,edge)
        finally:
            t.close()
