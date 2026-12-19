#!/usr/bin/env python3
"""Cold recovery, rejected installation, and offline restoration on kit copies."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import banked_disk_set as sets
import check_banked_recovery_console as rc
from check_banked_calls import check
from check_banked_commands import ROW
from install_banked import OFFSET


class Recovery:
    def __init__(self, ansi, mode):
        self.ansi, self.mode = ansi, mode

    def exercise(self, x):
        menu = rc.ANSI_MENU if self.ansi else rc.MENU
        x(b'', rc.HINT)
        x(b'R', menu)
        if self.mode == 'damaged':
            for action in (b'V', b'B', b'M'):
                reply = x(action, menu)
                check(b'Installation failed' in reply and b'Checks passed' not in reply, reply)
            x(b'H', b'System halted', b'System halted')
            return
        check(b'Checks passed' in x(b'V', menu), 'verify')
        check(b'Verify\r\nChecks passed' in x(b'L', menu), 'log')
        if self.mode == 'minimal':
            if self.ansi:
                x(b'S', rc.OFF_MENU)
            prompt = b'\rB31> _ \rB31> '
            reply = x(b'M', prompt)
            check(b'Startup skipped' in reply and b'Using installed drive defaults' in reply
                  and b'E: utilities' not in reply, reply[-200:])
            check(b'Active drives' in x(b'B0:CONFIG /SHOW\r', prompt), 'minimal CONFIG')
        else:
            x(b'R', rc.HINT)
            x(b'R', menu)
            prompt = ROW(b'B31> _ ')+ROW(b'B31> ') if self.ansi else b'\rB31> _ \rB31> '
            label = b'Banked 1.0.1   E: utilities'
            check((ROW(label) if self.ansi else label) in x(b'B', prompt), 'normal startup')
        x(b'exit\r', b'System halted', b'System halted')


def trial(kit, image, simulator, work):
    key = image.relative_to(kit/'factory')
    disks = work/'disks'
    tool = kit/'source/tools/banked_sysgen.py'
    backup = work/'backup'
    expected = json.loads((kit/'manifests'/key.with_suffix('.json')).read_text())
    sets.install(image, expected, disks)

    def offline(action, src, dst, success=True):
        result = subprocess.run([sys.executable, '-B', tool, action, src, dst], capture_output=True)
        check((result.returncode == 0) == success, result.stderr[-300:])

    def run(mode):
        scenario = Recovery(key.parts[0]=='ansi', mode)
        return rc.reference.console.run_console(work, SimpleNamespace(simulator=simulator),
            int(key.name,16), 'kit', scenario=scenario)[1]

    offline('export', disks, backup)
    offline('install', backup, disks, False)
    sets.verify(disks, expected)
    boot = disks/'drivea.dsk'
    raw = bytearray(boot.read_bytes())
    raw[OFFSET+126] ^= 1
    boot.write_bytes(raw)
    traces = {'damaged':run('damaged')}
    check(boot.read_bytes()==raw, 'recovery rewrote installation')
    disks.rename(work/'damaged')
    offline('install', backup, disks)
    sets.verify(disks, expected)
    traces['minimal'] = run('minimal')
    sets.verify(disks, expected)
    traces['restart'] = run('restart')
    with (backup/'disks/drivep.dsk').open('r+b') as stream:
        first = stream.read(1)[0]
        stream.seek(0)
        stream.write(bytes([first ^ 1]))
    offline('install', backup, work/'invalid', False)
    check(not (work/'invalid').exists(), 'published corrupt set')
    sets.verify(image, expected)
    return traces


if __name__ == '__main__':
    kit, simulator = (Path(v).resolve() for v in sys.argv[1:])
    results = {}
    for image in sorted((kit/'factory').glob('*/*/*')):
        with tempfile.TemporaryDirectory() as tmp:
            results[str(image.relative_to(kit/'factory'))] = trial(kit,image,simulator,Path(tmp))
    check(len(results)==8, 'missing profiles')
    print(json.dumps(results, indent=2))
