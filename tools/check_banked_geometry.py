"""Exercise variable FAT32 cluster sizes and sparse high LBAs on RC2014."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_usb import boot, check, FULL
from check_banked_tpa import BIG, HIGH, LOW


def format_card(path, sectors, spc):
    with path.open('xb') as f:
        f.truncate(sectors * 512)
    subprocess.run(['/sbin/newfs_msdos', '-F', '32', '-c', str(spc), '-S', '512',
                    '-s', str(sectors), '-h', '4', '-u', '16', '-o', '0', str(path)],
                   check=True)
    with path.open('rb') as f:
        sector = f.read(512)
    reserved, = struct.unpack_from('<H', sector, 14)
    size, = struct.unpack_from('<I', sector, 36)
    check(sector[13] == spc and sector[16] == 2, 'newfs geometry')
    return reserved, size, reserved + 2 * size


def exercise(w, lab, spc, fallback):
    usb = w/'volume.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    big = ('max62', '62 KiB COM passed') if fallback else BIG
    mode = LOW if fallback else HIGH
    if spc:
        reserved, fat, data = format_card(usb, 70000*spc+2048, spc)
        boot(w, lab, usb, [('mount /hosts', 'USB0:/'),
             ('dup /create d: usb0:/blank.dsk', 'Image created'),
             ('mount d: usb0:/blank.dsk', 'mounted read/write'),
             ('dir d:', 'NO FILE'), ('pip d:=a:ver.com[ov]', ''),
             ('dir d:', 'VER +COM'), big], selector=mode, timeout=210)
        with usb.open('rb') as f:
            f.seek(reserved * 512)
            table = f.read(fat * 512)
            check(table == f.read(fat * 512), 'FATs differ')
            f.seek(data * 512)
            directory = f.read(spc * 512)
            off = directory.index(b'BLANK   DSK')
            n = (struct.unpack_from('<H', directory, off+20)[0] << 16
                 | struct.unpack_from('<H', directory, off+26)[0])
            count = (FULL+512*spc-1)//(512*spc)
            for i in range(count):
                link, = struct.unpack_from('<I', table, 4*(n+i))
                check(link == (n+i+1 if i+1 < count else 0xfffffff), 'allocation mismatch')
        subprocess.run(['/sbin/fsck_msdos', '-n', str(usb)], check=True)
        print('PASS', spc*512, 'byte clusters', flush=True)
        return

    # Put an IBM image above 32 GiB. Its FAT entry is beyond sector
    # 65535 of the FAT, and the first data sector exceeds 16 bits too.
    spc = 8
    reserved, fat, data = format_card(usb, 34*2048*1024, spc)
    first = (1 << 23) + 128
    count = (FULL+4095)//4096
    start = (data+(first-2)*spc)*512
    alias = start % (1 << 33)
    marker = b'X'*FULL
    check(data > 65535 and fat > first//128 and alias > data*512, 'high test layout')
    with usb.open('r+b') as f:
        for copy in (0,1):
            f.seek((reserved+copy*fat)*512+4*first)
            for i in range(count):
                f.write(struct.pack('<I', first+i+1 if i+1 < count else 0xfffffff))
        row = bytearray(32)
        row[:11] = b'HIGH    DSK'
        row[11] = 32
        struct.pack_into('<H', row, 20, first >> 16)
        struct.pack_into('<HI', row, 26, first & 65535, FULL)
        f.seek(data*512)
        f.write(row)
        f.seek(alias)
        f.write(marker)
        f.seek(start)
        f.write((lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'\xe5'))
    boot(w, lab, usb, [('mount /hosts','USB0:/'),
         ('mount d: usb0:/high.dsk', 'mounted read/write'),
         ('dir d:', 'CATALOG +104'),
         ('dup /format d:', [('Type Y to confirm','Y'),('Image formatted','')]),
         ('dir d:', '241K FREE'), big], selector=mode, timeout=150)
    with usb.open('rb') as f:
        f.seek(alias)
        check(f.read(FULL) == marker, 'wrapped write at low address')
        f.seek(start)
        raw = bytearray((lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL,b'\xe5'))
        for i in range(16):
            p = (52+(i*6)%26+i//13)*128
            raw[p:p+128] = b'\xe5'*128
        check(f.read(FULL) == raw, 'unexpected high write')
    print('PASS 34 GiB host and high FAT index, low alias unchanged', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    parser.add_argument('--fallback', action='store_true')
    parser.add_argument('--spc', nargs='+', type=int, default=[0,1,2,4,8,16,32,64],
                        choices=[0,1,2,4,8,16,32,64], help='0 tests high LBAs')
    args = parser.parse_args()
    for spc in args.spc:
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp), args.lab.resolve(), spc, args.fallback)
