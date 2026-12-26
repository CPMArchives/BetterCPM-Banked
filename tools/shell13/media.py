"""Check CP/M cold-start files and live helper read recovery on disposable copies."""
import argparse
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
args = p.parse_args()
if not __debug__:
    p.error('run with assertions enabled')
sim = args.emulator.resolve()
edge = 'PASS 64512 through FCFFh' if args.k==63 else '62 KiB COM passed'
for mode in ['helper','missing'] if args.k==63 else ['helper']:
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w/'disks/images').mkdir(parents=True)
        (w/'diskdefs').write_text(DISKDEFS)
        disk = w/'disks/drivea.dsk'
        shutil.copyfile(args.image,disk)
        if mode=='missing':
            subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw',disk,'0:MMSINIT.COM'],
                           cwd=w,check=True)
        t=Terminal(sim,w,command=[str(sim)])
        try:
            def send(line,mark):
                t.type_command(line)
                t.expect(mark,15)
                t.expect(PROMPT,15)
            t.expect(PROMPT,15)
            if mode=='missing':
                send('mmsfree','MMS unavailable')
                assert b'MMSINIT' in t.data
            send('rsx load shell','RSX updated')
            if mode=='helper':
                with disk.open('r+b',buffering=0) as f:
                    f.seek(0x9b80)
                    data = f.read(512)
                    assert crc_hqx(data,65535)==0
                    f.seek(0x9b80+500)
                    f.write(bytes([data[500]^1]))
                    send('ver /v','Shell IO')
                    f.seek(0x9b80)
                    f.write(data)
            send('big',edge)
            send('rsx unload shll','RSX updated')
            print('PASS',mode,args.k,edge)
        finally:
            t.close()
