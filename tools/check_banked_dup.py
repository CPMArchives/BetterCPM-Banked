"""Qualify DUP on disposable Banked RAM disks and mounted images."""
import argparse
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from unittest.mock import patch

from test_romwbw_system import Terminal
from check_banked_large_usb import sample
from check_banked_linear import session, check, digest
from check_banked_usb import boot, FULL, read_image, library

VERIFY = 'All sectors readable'
DONE = 'Image formatted'
RAM = 'RAM disk formatted'
YES = 'Type Y to confirm'
BIG = '62 KiB COM passed'


def format_drive(drive, *, full=False, result=DONE):
    return (f'dup /format {drive}:' + (' /full' if full else ''),
            [(YES, 'Y'), (result, '')])


def ram():
    yield 'dup /help', '/VERIFY'
    yield 'dup /format a:', 'active virtual image'
    yield 'dup /verify a:', 'active virtual image'
    yield 'dup /format d:', 'active virtual image'
    yield 'config /set m ram', 'Drive changed'
    yield 'pip m:=a:big.com[ov]', ''
    yield 'dup /verify m: /full', 'Usage'
    yield 'dup /format m: /fullx', 'Usage'
    yield 'dup /verify m:', VERIFY
    yield 'dup /format m:', [(YES, 'N'), ('Cancelled', '')]
    yield 'm:big', BIG
    yield format_drive('m', result=RAM)
    yield 'dir m:', '248K FREE'
    yield 'pip m:=a:big.com[ov]', ''
    yield format_drive('m', full=True, result=RAM)
    yield 'dir m:', '248K FREE'
    yield 'big', BIG


def floppy(mount, read):
    before = read()
    yield mount, 'mounted read/write'
    yield 'dup /check d:', VERIFY
    yield 'dup /format d:', [(YES, 'N'), ('Cancelled', '')]
    check(read() == before, 'verify or cancel changed floppy')
    yield format_drive('d')
    expected = bytearray(before)
    for i in range(16):
        start = (52 + (i*6)%26 + i//13)*128
        expected[start:start+128] = bytes([229])*128
    check(read() == expected, 'quick format changed data outside IBM3740 directory')
    yield 'dir d:', '241K FREE'
    yield format_drive('d', full=True)
    check(read() == bytes([229])*FULL + before[FULL:], 'full format or final sector padding')
    yield 'dup /verify d:', VERIFY
    yield 'big', BIG


def guards(w, sim, disk):
    # Exercise the active drive and a moved system disk from a D prompt.
    before = digest(disk)
    term = Terminal(sim, w, command=[str(sim)])
    try:
        for drive, cmd, marker in [
                ('A', 'config /bind e 3 ibm3740', 'Drive changed'),
                ('A', 'mount d: work.dsk', 'mounted read/write'),
                ('A', 'dup /format e:', 'active virtual image'),
                ('A', 'd:', ''),
                ('D', 'a:dup /format d:', 'write protection'),
                ('D', 'a:config /swap a b', 'Drive changed'),
                ('D', 'b:dup /format b:', 'active virtual image')]:
            term.expect(rf'\r{drive}0(?: \[ROOT\])?> _ \r{drive}0')
            term.type_command(cmd)
            if marker:
                term.expect(marker)
    finally:
        term.close()
    check(digest(disk) == before, 'drive guard changed media')
    print('PASS inactive alias, current drive and moved system disk')


def linear(w, lab, rom):
    folder = w/'disks/images'
    folder.mkdir(parents=True)
    shutil.copyfile(lab/'disks/drivea.dsk', w/'disks/drivea.dsk')
    disk = folder/'WORK.DSK'
    disk.write_bytes((rom/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'Z'))
    original = digest(disk)
    with patch.dict(os.environ, CPMSIM_WRITABLE=disk.name):
        guards(w, lab/'cpmsim', disk)
        def actions():
            yield from ram()
            yield 'dup', [('Your choice', 'A'), ('Choose logical', 'M'),
                          ('Quick directory', 'F'), (YES, 'Y'), (RAM, ''),
                          ('Push ENTER', '\r'), ('Your choice', 'C'),
                          ('Choose logical', 'M'), (VERIFY, ''),
                          ('Push ENTER', '\r'), ('Your choice', '\x03')]
            yield 'mount d: work.dsk /ro', 'mounted read-only'
            yield 'dup /verify d:', VERIFY
            yield 'dup /format d:', 'write protection'
            yield 'mount d: /u', 'offline'
            check(digest(disk) == original, 'read-only image changed')
            yield from floppy('mount d: work.dsk', disk.read_bytes)
            # A read error in the final partial sector must not be missed.
            disk.write_bytes(disk.read_bytes()[:-1])
            yield 'dup /verify d:', 'Verify failed at sector 0x0001F4'
        session(lab/'cpmsim', w, actions())
    print('PASS cpmsim RAM, read-only, cancellation, quick/full, short read and BIG')


def large(w, lab):
    folder = w/'disks/images'
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(lab/'disks/drivea.dsk', w/'disks/drivea.dsk')
    sample(folder, 'Z80HDB')
    disk = folder/'Z80HDB.DSK'
    def actions():
        yield 'config /set h hosthd z80hdb', 'Drive changed'
        yield 'mount h: z80hdb.dsk', 'mounted read/write'
        yield format_drive('h')
        with disk.open('rb') as f:
            check(f.read(262144) == b'\xe5'*262144, 'wide directory')
            f.seek(-128, 2)
            check(f.read() == bytes([127])*128, 'last record changed')
        yield format_drive('h', full=True)
        with disk.open('rb') as f:
            for i in range(512):
                check(f.read(1048576) == b'\xe5'*1048576, f'full format failed at MiB {i}')
        yield 'dup /verify h:', VERIFY
        with disk.open('r+b') as f:
            f.truncate(536870911)
        yield 'dup /verify h:', 'Verify failed at sector 0x0FFFFF'
        yield 'big', BIG
    with patch.dict(os.environ, CPMSIM_WRITABLE=disk.name):
        session(lab/'cpmsim', w, actions(), timeout=1800)
    print('PASS 512 MiB directory, complete fill and last-sector read error')


def romwbw(w, lab):
    usb = w/'usb.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    # Use a deliberately fragmented floppy and sentinel bytes beyond EOF.
    source = w/'source'
    source.mkdir()
    shutil.copyfile(lab/'SIGM/SIGMV104.DSK', source/'SIGMV104.DSK')
    library(w, source, usb)
    with usb.open('r+b') as f:
        _, offsets = read_image(f, b'SIGMV104DSK')
        end = offsets[-1] + FULL % 8192
        f.seek(end)
        f.write(b'X'*256)
    def read():
        with usb.open('rb') as f:
            data, _ = read_image(f, b'SIGMV104DSK')
            f.seek(end)
            return data + f.read(256)
    def actions():
        yield from ram()
        yield from floppy('mount d: usb0:/sigm/sigmv104.dsk', read)
    boot(w, lab, usb, actions(), timeout=120)
    print('PASS RomWBW RAM, USB directory, full format, verification and BIG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('linear', type=Path)
    parser.add_argument('rom', type=Path)
    parser.add_argument('--large', action='store_true', help='also fill and scan 512 MiB')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        linear(work, args.linear.resolve(), args.rom.resolve())
        romwbw(work, args.rom.resolve())
        if args.large:
            large(work, args.linear.resolve())
