"""Check the dual RomWBW drive on disposable media in both memory layouts."""
import argparse
import os
from pathlib import Path
import shutil
import time
import tty
from tempfile import TemporaryDirectory
from test_romwbw_system import Terminal


def exercise(sim, rom, image, fallback, capture):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copyfile(image, work/'test.ide')
        term = Terminal(sim, work, command=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide'])
        ready = r'\rA0 \[ROOT\]>  \rA0 \[ROOT\]> '
        try:
            tty.setraw(term.master)
            term.expect('Boot .*Help.*:',30)
            # Same serial boot menu pacing as the MMS integration runner.
            time.sleep(.45)
            os.write(term.master,b'2')
            time.sleep(.2)
            os.write(term.master,b'\r')
            term.expect('Enter = auto')
            os.write(term.master,b'6' if fallback else b'\r')
            term.expect('62K / manual' if fallback else '63K / qualified')
            term.expect(ready,240)
            for line, expected in [('',b''), ('DIR FRED.DAT',b'NO FILE'),
                                   ('DIR VER.COM',b'VER'), ('TYPE FRED.DAT',b'NO FILE'),
                                   ('VER',b'BetterCP/M'), ('ECHO A_B',b'A_B')]:
                start = term.cursor
                term.type_command(line)
                term.expect(ready,90)
                data = bytes(term.data[start:term.cursor])
                assert b'> _ \r' not in data
                # Count LF independently of host CR transport.
                rows = data.split(b'\n')[1:-1]
                assert all(row.strip(b'\r') for row in rows),data
                assert (expected in b''.join(rows)) if line else not rows
                print(repr(line),rows,flush=True)
        finally:
            capture.write_bytes(term.data)
            term.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('sim','rom','image','capture'):
        parser.add_argument(key,type=lambda s:Path(s).resolve())
    parser.add_argument('--fallback',action='store_true')
    assert __debug__
    exercise(**vars(parser.parse_args()))
