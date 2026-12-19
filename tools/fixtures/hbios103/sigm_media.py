"""Add private read-only IBM 3740 image slots to an RC2014 session copy."""
from pathlib import Path
import re
import struct
import sys

HEADER = 1024
BOOT_IO = HEADER + 4096
LIBRARY = HEADER + 16*16640*512
STRIDE = 512*512


def attach(session, source):
    paths = sorted(source.iterdir()) if source.is_dir() else [source]
    entries = {}
    for path in paths:
        match = re.fullmatch(r'SIGMV?(\d{1,3})\.DSK', path.name, re.I)
        if not match or not path.is_file():
            continue
        n = int(match[1])
        if n == 0 or n in entries:
            raise ValueError(f'invalid or duplicate volume number at {path}')
        if not 2*26*128+2048 <= path.stat().st_size <= 77*26*128:
            print(f'Skipping {path.name} (not a raw IBM 3740 size)', file=sys.stderr)
            continue
        entries[n] = path
    if not entries:
        raise ValueError('expected SIGMVnnn.DSK files from the IBM 3740 collection')
    if session.stat().st_size != LIBRARY:
        raise ValueError('expected a fresh 16-slice Banked RC2014 session')
    inventory = bytearray(128)
    with session.open('r+b') as f:
        for n, path in sorted(entries.items()):
            data = path.read_bytes()
            if len(data) > 77*26*128:
                raise ValueError(f'oversize image {path}')
            f.seek(LIBRARY+n*STRIDE)
            f.write(data.ljust(STRIDE, b'\xe5'))
            inventory[n//8] |= 1 << (n%8)
        sectors = (f.tell()-HEADER)//512
        # Update CHS and 28-bit LBA capacity in EmulatorKit's IDENTIFY sector.
        for word in (1, 54):
            f.seek(512+word*2)
            f.write(struct.pack('<H', sectors//64))
        for word in (57, 60):
            f.seek(512+word*2)
            f.write(struct.pack('<I', sectors))
        f.seek(BOOT_IO+0x380)
        f.write(inventory)
        f.seek(BOOT_IO+35)
        f.write(b'\x02')
    return sorted(entries)


def floppy(session, source):
    if source.stat().st_size != 819200 or session.stat().st_size != LIBRARY:
        raise ValueError('expected an 800 KiB MMI008 data image and a fresh session')
    with session.open('r+b') as f:
        f.seek(HEADER + (3*16640+256)*512)
        f.write(source.read_bytes())
        f.seek(BOOT_IO+35)
        f.write(b'\x01')


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[2] not in ('--sigm', '--mmi008'):
        sys.exit('Use the RC2014 launcher with --sigm FOLDER or --mmi008 IMAGE')
    session, source = Path(sys.argv[1]), Path(sys.argv[3])
    try:
        if sys.argv[2] == '--mmi008':
            floppy(session, source)
            print('D: temporary copy of', source)
        else:
            nums = attach(session, source)
            print('Available SIG/M volumes', *nums)
            print(f'At A0> enter MOUNT D: {nums[0]} then DIR D: or use MOUNT D: /U to eject.')
    except (ValueError, OSError) as error:
        sys.exit(str(error))
