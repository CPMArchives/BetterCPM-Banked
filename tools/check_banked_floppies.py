"""Exercise fresh copies of each 1.0.3 disk set with the kit simulator."""
import hashlib
import json
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENU = b'[H]alt > '
BOOT = b'Enter: boot\r\n'


def check(kit, volume, sim, exercise=None):
    info = json.loads((volume/'inventory.json').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        disks = work/'disks'
        disks.mkdir()
        for v in info['disks']:
            file = 'drive'+v['area'][0].lower()+'.dsk'
            data = (volume/file).read_bytes()
            assert len(data)==info['kib']*1024 and hashlib.sha256(data).hexdigest()==v['sha256']
            (disks/file).write_bytes(data)
        for letter in 'bcdefghijklmnop':
            image = disks/f'drive{letter}.dsk'
            if not image.exists():
                image.write_bytes(b'\xe5'*((320 if letter=='o' else 360)*1024))
        shutil.copyfile(ROOT/'sdk/banked/diskdefs',work/'diskdefs')
        def copy(*args):
            subprocess.run(['cpmcp','-T','raw','-f','banked',*args],cwd=work,check=True)
        copy(kit/'source/demo/abi2/8000/driveb.dsk','0:big.com','big.com')
        assert (work/'big.com').stat().st_size==63488
        copy(disks/'driveh.dsk','big.com','0:')
        host, guest = socket.socketpair()
        with host, guest, subprocess.Popen([sim,'-z','-m','00','-d','disks'],cwd=work,
                              stdin=guest,stdout=guest,stderr=guest) as proc:
            prompt = 'A0 [ROOT]'
            count = 0
            def send(keys, want='', end=None):
                nonlocal count
                host.sendall(keys if isinstance(keys,bytes) else (keys+'\r').encode())
                mark = end if end is not None else f'\r{prompt}> _ \r{prompt}> '.encode()
                buf = b''
                deadline = time.monotonic()+5
                while time.monotonic()<deadline and len(buf)<500000:
                    if select.select([host],[],[],.04)[0]:
                        buf += host.recv(16384)
                        if mark and buf.endswith(mark):
                            break
                    elif not mark and want.encode() in buf:
                        break
                if not buf.endswith(mark) or want.encode() not in buf:
                    raise ValueError((keys,want,mark,buf[-340:]))
                count += 1
                return buf
            try:
                send(b'',end=BOOT)
                send(b'\r','Named-directory set loaded')
                if exercise:
                    exercise(send, volume, work)
                    return count
                send('stat log','Checks passed')
                send('stat mem','63488 bytes')
                send('path','[ROOT]')
                for v in info['disks']:
                    send('dir '+v['area'],f"{len(v['files'])} FILES, {v['used']}K TOTAL, {v['free']}K FREE")
                    send('dup /check '+v['area'][0]+':','All tracks checked')
                send('type banked.txt','1.0.3')
                send('config /show','ROOT')
                send('config /iobyte=65','Startup settings saved')
                send('cold',end=BOOT)
                send(b'\r','A0:DEV LST=CRT')
                example = next(v for v in info['disks'] if 'ASK.SUB' in v['files'])
                prompt=example['area'][:2]+' ['+example['name']+']'
                send(example['area'])
                send('submit ask','Both lines returned')
                prompt='H0'
                send('h:')
                send('pip sample.txt=a0:banked.txt')
                send('type sample.txt','1.0.3')
                send('ren other.txt=sample.txt','1 FILES RENAMED')
                send('noah /add demo.lbr other.txt','1 file added')
                send('noah /test demo.lbr','CRC OK')
                send('help stat','Banked storage and memory',b'')
                send(b'Q')
                send('fdb','Entries: 108',b'')
                send('D','catalogue ID',b'')
                send('MMF017','Format details/compare',b'')
                send('Q','Entries: 108',b'')
                send('Q')
                send('config', 'Your choice:', b'')
                send(b'D','[X] FDB',b'')
                send(b'X','Entries: 108',b'')
                send('Q')
                send('big','62 KiB COM passed')
                send('cpx list','62K')
                send('cold',end=BOOT)
                send(b'R',end=MENU)
                send(b'V','Checks passed',MENU)
                prompt='A0'
                send(b'M','Startup skipped')
                send('dir','STARTUP  SUB')
                host.sendall(b'exit\r')
                proc.wait(timeout=4)
            finally:
                if proc.poll() is None:
                    proc.kill()
        size = info['disks'][0]['off']*int(info['kib']*1024)//info['tracks']
        assert (volume/'drivea.dsk').read_bytes()[:size]==(disks/'drivea.dsk').read_bytes()[:size]
        return count


if __name__ == '__main__':
    kit, images, sim = [Path(p).resolve() for p in sys.argv[1:]]
    errors = []
    for v in sorted(images.glob('*/inventory.json')):
        try:
            print(v.parent.name,check(kit,v.parent,sim),'passed',flush=True)
        except Exception as exc:
            print(v.parent.name,repr(exc),flush=True)
            errors.append(v.parent.name)
    if errors:
        raise SystemExit(errors)
