"""Exercise disposable RC2014 media with SIG/M archive volumes 104 and 105."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from check_banked_hbios_62k import PROMPT, Terminal, check
from fixtures.hbios103.sigm_media import LIBRARY, attach, floppy
from romwbw_media import DIRECTORY, SIZE


def exercise(lab, source):
    base = lab/'Banked-RC2014.ide'
    rom = lab/'RCZ80_std.rom'
    rc = lab/'rc2014'
    for archive in (False, True):
        with TemporaryDirectory() as folder:
            work = Path(folder)
            disk = work/'session.ide'
            disk.write_bytes(base.read_bytes())
            if archive:
                check({104,105}.issubset(attach(disk, source)), 'need SIG/M 104 and 105')
                with disk.open('rb') as f:
                    f.seek(LIBRARY)
                    before = f.read()
            else:
                blank = work/'blank.dsk'
                blank.write_bytes(bytes([229])*819200)
                floppy(disk, blank)
                with disk.open('r+b') as f:
                    f.seek(1024+3*SIZE+DIRECTORY+819200)
                    guard = b'G'*(SIZE-DIRECTORY-819200)
                    f.write(guard)
            command = [str(rc), '-b', '-a', '-f', '-r', str(rom), '-i', disk.name]
            term = Terminal(rc, work, command=command)

            def send(line, marker):
                if len(line) > 24:
                    term.type_command(line)
                else:
                    for byte in (line+'\r').encode():
                        os.write(term.master, bytes([byte]))
                        time.sleep(.065)
                term.expect(marker, 45)
                term.expect(PROMPT, 30)

            try:
                term.expect(r'Boot \[H=Help\]:')
                time.sleep(.4)
                send('2', 'Named-directory set loaded')
                if archive:
                    send('mount d: 104', 'mounted read only')
                    send('config /show', 'D: +IBM 3740 image')
                    send('config /logical=d /physical=2 /format=hd512', 'Image format is fixed')
                    send('dup /format d:', 'DUP needs a writable floppy image')
                    send('pip p:test.txt=d:-catalog.104[O]', '')
                    send('mount d: /u', 'D: offline')
                    send('mount /l d:', 'D: +offline')
                    send('config /logical=d /physical=2 /format=hd512', 'Drive unavailable')
                    send('mount d: 105', 'mounted read only')
                    send('type d:-catalog.105', 'Volume 105')
                    send('mount d: 000', 'MOUNT /L or')
                    send('dir d:', 'CATALOG +105')
                    send('type p:test.txt', 'Volume 104')
                else:
                    send('config /show', 'D: +MMI008 image')
                    send('config /logical=d /physical=2 /format=hd512', 'Image format is fixed')
                    send('pip d:copy.com=a:mount.com[O]', '')
                    send('pip p:back.com=d:copy.com[O]', '')
                    send('p:back /l', 'D: +MMI008')
                send('big', '62 KiB COM passed')
            finally:
                term.close()
            with disk.open('rb') as f:
                if archive:
                    f.seek(LIBRARY)
                    check(f.read() == before, 'archive library changed')
                else:
                    f.seek(1024+3*SIZE+DIRECTORY+819200)
                    check(f.read(len(guard)) == guard, 'MMI008 tail changed')
            print('PASS', 'SIG/M' if archive else 'MMI008', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    parser.add_argument('sigm', type=Path)
    args = parser.parse_args()
    exercise(args.lab.resolve(), args.sigm.resolve())
