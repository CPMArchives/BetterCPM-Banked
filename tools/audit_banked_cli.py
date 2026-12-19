"""Compare cpmsim command replies. Run only in disposable media copies."""
import json
import os
from pathlib import Path
import socket
import select
import shutil
import subprocess
import sys
import tempfile
import time

from pack_banked_utilities import LAYOUT, NATIVE

NAMES = sorted(set(' '.join(LAYOUT.values()).split()) | NATIVE | {'link', 'sysgen'})
EXTRA = ['rsx list', 'rsx /l', 'cpx list', 'ver', 'ver /banner', 'stat mem',
         'ver /v', 'mount', 'mount /list', 'mount /l p:', 'mount /list a:',
         'rsx /helpful', 'ver /verbose','rsx list extra', 'config /show',
         'path', 'time /provider', 'dir /help /ver']


def probe(sim, image, banked, case):
    with tempfile.TemporaryDirectory() as folder:
        disks = Path(folder)/'disks'
        disks.mkdir()
        for disk in image.glob('drive?.dsk'):
            shutil.copyfile(disk,disks/disk.name)
        master, slave = (s.detach() for s in socket.socketpair())
        prompt = b'B31> ' if banked else b'A0> '
        end = b'\r'+prompt+b'_ \r'+prompt

        def read(suffix, timeout):
            data = bytearray()
            until = time.monotonic()+timeout
            while time.monotonic()<until and len(data)<100000:
                if select.select([master],[],[],.05)[0]:
                    data.extend(os.read(master,16384))
                    if data.endswith(suffix):
                        return bytes(data), True
                elif proc.poll() is not None:
                    break
            return bytes(data), False

        try:
            proc = subprocess.Popen([sim,'-z','-m','00','-d','disks'],cwd=folder,
                                    stdin=slave,stdout=slave,stderr=slave)
            if banked:
                if not read(b'Enter: boot\r\n',5)[1]:
                    raise RuntimeError('Missing recovery prompt')
                os.write(master,b'\r')
            boot, ok = read(end,6)
            if not ok:
                raise RuntimeError(boot[-300:])
            # Standard's startup PATH excludes the supplemental D: volume.
            cmd = case
            if not banked and case.split()[0] in ('compare','patch','noah'):
                cmd = 'd:'+case
            os.write(master,(cmd+'\r').encode())
            data, ok = read(end,2)
            reply = data.split(b'\r\n',1)[-1].removesuffix(end).removesuffix(prompt)
            return dict(returned=ok, output=reply.decode('ascii','replace').replace('\r','').strip())
        finally:
            if 'proc' in locals():
                proc.kill()
                proc.wait()
            os.close(master)
            os.close(slave)


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    sim, image, edition = sys.argv[1:4]
    banked = edition == 'banked'
    cases = sys.argv[4:] or [name+' '+option for name in NAMES if name!='sysgen' or not banked
                            for option in ('/help','/h','/ver','/ver /help /bogus')] + EXTRA
    with ThreadPoolExecutor(max_workers=2) as pool:
        print(json.dumps(dict(zip(cases,pool.map(lambda c: probe(Path(sim).resolve(),
              Path(image),banked,c),cases))),indent=2))
