"""Exercise CONFIG persistence and cancellation in independent cold boots."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from check_banked_utilities import ANSI


def check_profile(profile):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(profile, Path(tmp)/'disks')
        def boot(expected, actions):
            master, slave = socket.socketpair()
            with master, slave, subprocess.Popen([sim,'-z','-m','00','-d','disks'],cwd=tmp,
                    stdin=slave,stdout=slave,stderr=slave) as proc:
                try:
                    for keys, pattern in [('', 'Enter: boot'), ('\r',expected)]+actions:
                        master.sendall(keys.encode())
                        data = b''
                        until = time.monotonic()+6
                        while time.monotonic()<until:
                            master.settimeout(.1)
                            try:
                                data += master.recv(16384)
                            except socket.timeout:
                                if pattern.encode() in ANSI.sub(b'',data):
                                    break
                        else:
                            raise RuntimeError((profile,keys,pattern,ANSI.sub(b'',data)[-240:]))
                finally:
                    proc.kill()
        menu = 'Configuration options'
        pending = 'Pending change'
        save = [('S','Save for cold boot?'), ('Y','Startup settings saved')]
        initial = 'Try B1:WHO'
        boot(initial,[('config\r',menu),('A','B0:INFO'),('E','New command'),
                      ('G0:VER\r',menu),('B','Pending list device'),('C',pending),('\r',menu),
                      ('S','Save for cold boot?'),('N',menu),('\x03','B31>')])
        boot(initial,[('config /iobyte=193\r','Startup settings saved'),
                      ('config /startup="G0:VER"\r',pending),('\r','Pending startup command: G0:VER'),
                      ('\x03',menu)]+save)
        boot('G0:VER',[('dev\r','NUL      LST  * LST:'),('config /default\r',pending),
                       ('\r','Pending startup command: B0:INFO'),('\x03',menu),
                       ('B','Pending list device'),('A',pending),('\r',menu)]+save)
        boot(initial,[('dev\r','CRT  CON LST  * LST:')])
        return str(profile.relative_to(kit/'factory')),dict(boots=4,cancel=True,command='G0:VER',
                                                            routes=['NUL','CRT'],restored=True)


if __name__=='__main__':
    kit, sim = (Path(p).resolve() for p in sys.argv[1:3])
    profiles = sorted((kit/'factory').glob('*/*/*'))
    assert len(profiles)==8
    with ThreadPoolExecutor(max_workers=4) as pool:
        print(json.dumps(dict(pool.map(check_profile,profiles)),indent=2))
