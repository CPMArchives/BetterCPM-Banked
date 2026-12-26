"""Check CONFIG across three boots of one disposable dual-layout MMS disk."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import os
import shutil
import time

from check_banked_tpa import BIG, HIGH, LOW, OVER, SAVED, STAT, reserved, snapshot
from test_romwbw_system import Terminal


def layouts(simulator, rom, source):
    with TemporaryDirectory() as directory:
        work = Path(directory)
        disk = work/'session.ide'
        shutil.copyfile(source, disk)
        command = [str(simulator.resolve()), '-b', '-a', '-f', '-r', str(rom.resolve()),
                   '-i', disk.name]

        def boot(selector, commands):
            key, banner = selector
            term = Terminal(simulator, work, command=command)
            try:
                term.expect('Boot .*Help.*:', 30)
                time.sleep(.45)
                os.write(term.master, b'2')
                time.sleep(.2)
                os.write(term.master, b'\r')
                term.expect('Enter = auto')
                os.write(term.master, key)
                term.expect(banner)
                prompt = r'ROOT\]> _ \rA0 \[ROOT\]> '
                term.expect(prompt)
                for line, pattern in commands:
                    term.type_command(line)
                    term.expect(pattern, 35)
                    term.expect(prompt)
                print('PASS', banner, flush=True)
            finally:
                term.close()

        initial = reserved(disk)
        boot(HIGH, [STAT, BIG, ('config /set m ram', 'Drive changed'), SAVED])
        first = snapshot(initial, disk, 27, 41)
        boot(LOW, [('stat mem', '63488 bytes'), ('max62', '62 KiB COM passed'),
                   ('over62', OVER[1]), ('config /show', 'M: +RAM256'),
                   ('config /swap m n', 'Drive'), SAVED])
        second = snapshot(first, disk, 31, 42)
        boot(HIGH, [('config /show', 'N: +RAM256'), ('mmsinit', 'MD0 assigned'),
                    ('mmsfree', 'MMS unavailable'), BIG, OVER, STAT])
        if reserved(disk) != second:
            raise AssertionError('Unexpected system sector changes on final boot')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('simulator', 'rom', 'source'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    layouts(args.simulator, args.rom, args.source)
