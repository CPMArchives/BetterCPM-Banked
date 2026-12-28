"""Verify cold refusal before entry when the required segment is absent or damaged."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_banked_cpx import DISKDEFS, Terminal


def exercise(root, lab, mode, fault):
    path = root / ('plain' if mode == 'cp' else 'enabled')
    path /= '62/disks/drivea.dsk' if mode == 'cl' else 'disks/drivea.dsk'
    name = '0:B2LO.SYS' if mode == 'cl' else '0:B2HI.SYS'
    with TemporaryDirectory() as temp:
        w = Path(temp)
        (w/'disks/images').mkdir(parents=True)
        disk = w/'disks/drivea.dsk'
        disk.write_bytes(path.read_bytes())
        (w/'diskdefs').write_text(DISKDEFS)
        def cpm(command, *args):
            subprocess.run([command, '-T', 'raw', '-f', 'bettercpm-romwbw',
                            str(disk), *args], cwd=w, check=True)
        cpm('cpmcp', name, 'part')
        cpm('cpmrm', name)
        if fault != 'missing':
            data = bytearray((w/'part').read_bytes())
            assert len(data) == 8192
            data[0] ^= 1
            (w/'part').write_bytes(data[:128] if fault == 'short' else data)
            cpm('cpmcp', 'part', name)
        sim = (lab/'Banked-linear/cpmsim').resolve()
        t = Terminal(sim, w, command=[str(sim)])
        try:
            t.expect('Enter: boot', 30)
            os.write(t.master, b'\r')
            reason = dict(missing='O', short='R', corrupt='C')[fault]
            t.expect(reason+' B2 segment failed', 15)
            assert b'A0:INFO' not in t.data
            print('PASS', mode, fault, reason)
        finally:
            t.close()


if __name__ == '__main__':
    for m in ('cp','cm','cl'):
        for f in ('missing','short','corrupt'):
            exercise(Path(sys.argv[1]), Path(sys.argv[2]), m, f)
