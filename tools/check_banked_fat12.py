"""Qualify packed FAT12 creation, cross-sector links and fragmented I/O on disposable media."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_dup import format_drive
from check_banked_fat16 import row
from check_banked_tpa import HIGH, LOW, BIG
from check_banked_usb import FULL, boot, check, extract_ibm

SECTOR = 512
SIZE = 4096*SECTOR
BASE = 2048*SECTOR


def blank(w, name):
    path = w/name
    with path.open('xb') as f:
        f.truncate(SIZE)
    subprocess.run(['/sbin/newfs_msdos', '-F', '12', '-c', '1', '-S', '512',
                    '-s', '4096', '-h', '4', '-u', '16', '-o', '0', path], check=True)
    return bytearray(path.read_bytes())


def geometry(disk):
    reserved, copies, entries = struct.unpack_from('<HBH', disk, 14)
    span = int.from_bytes(disk[22:24], 'little')*SECTOR
    start = reserved*SECTOR
    root = start+copies*span
    data = root+entries*32
    check(disk[13] == 1 and copies == 2 and 3000 < (SIZE-data)//512 <= 4078, 'geometry')
    return start, span, root, data


def link(table, cluster, value=None):
    pos = cluster*3//2
    shift = 4*(cluster & 1)
    old, = struct.unpack_from('<H', table, pos)
    if value is not None:
        struct.pack_into('<H', table, pos, (old & ~(4095 << shift)) | (value << shift))
    return (old >> shift) & 4095


def chain(disk, ids):
    start, span, _, _ = geometry(disk)
    table = memoryview(disk)[start:start+span]
    for n, value in zip(ids, ids[1:]+[0xfff]):
        link(table, n, value)
    disk[start+span:start+span*2] = table


def partition(disk):
    prefix = bytearray(BASE)
    prefix[510:512] = b'\x55\xaa'
    struct.pack_into('<B3xII', prefix, 450, 1, BASE//512, len(disk)//512)
    struct.pack_into('<I', disk, 28, BASE//512)
    return prefix+disk+bytes(BASE)


def exercise(w, lab, mode):
    usb, sd = w/'usb.img', w/'sd.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    src = blank(w, 'src')
    _, _, root, data = geometry(src)
    image = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'\xe5')
    # Odd 341 and even 682 both straddle FAT sectors. Each begins
    # a fragmented checkpoint group, forcing the resident decoder too.
    ids = [1000+i*2 for i in range(501)]
    ids[0], ids[4] = 341, 682
    chain(src, ids)
    chain(src, [2])
    src[root:root+32] = row(b'IMAGES     ', 2)
    src[data:data+96] = (row(b'.          ', 2)+row(b'..         ', 0)
                         +row(b'SOURCE  DSK', ids[0], FULL))
    for i, n in enumerate(ids):
        at = data+(n-2)*512
        src[at:at+512] = image[i*512:i*512+512].ljust(512, b'X')
    usb.write_bytes(src)

    dst = blank(w, 'dst')
    start, span, root, dest = geometry(dst)
    # Entry 340 shares a byte with the first allocated entry, 341.
    chain(dst, list(range(2,341)))
    dst[root:root+32] = row(b'GUARD   BIN', 2, 339*512)
    dst[dest:dest+339*512] = b'G'*(339*512)
    before = partition(dst)
    sd.write_bytes(before)
    boot(w, lab, usb, [
        ('mount /dir usb0:/images/', 'SOURCE.DSK'),
        ('mount d: usb0:/images/source.dsk', 'FAT12 image mounted'),
        ('dir d:', 'CATALOG +104'),
        ('dup /create e: sd0:/new.dsk', 'Image created'),
        ('mount e: sd0:/new.dsk', 'FAT12 image mounted'),
        ('pip e:=d:zcpr2.idx[ov]', ''), ('dir e:', 'ZCPR2 +IDX'),
        format_drive('d', full=True),
        BIG if mode == HIGH else ('max62', '62 KiB COM passed')],
        sd=sd, selector=mode, timeout=100)
    for i, n in enumerate(ids):
        at = data+(n-2)*512
        size = min(512, FULL-i*512)
        src[at:at+size] = b'\xe5'*size
    check(usb.read_bytes() == src, 'fragmented format or slack damage')
    result = sd.read_bytes()
    disk = result[BASE:BASE+SIZE]
    chain(dst, list(range(341,842)))
    check(disk[:root+32] == dst[:root+32], 'packed FAT, mirrors or guard entry')
    check(disk[root+32:root+43] == b'NEW     DSK' and
          struct.unpack_from('<HI', disk, root+32+26) == (341, FULL), 'directory')
    at = dest+339*512
    check(result[:BASE] == before[:BASE] and disk[root+64:at] == dst[root+64:at]
          and result[BASE+at+FULL:] == before[BASE+at+FULL:], 'unexpected write')
    filename = b'ZCPR2   IDX'
    check(extract_ibm(image, filename) == extract_ibm(disk[at:at+FULL], filename), 'PIP')
    (w/'dst').write_bytes(disk)
    subprocess.run(['/sbin/fsck_msdos', '-n', w/'dst'], check=True)
    print('PASS', mode[1], 'FAT12 packed links, mirrors, fragmented format and PIP')


def refusals(w, lab):
    usb, sd = w/'usb.img', w/'sd.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    # Both malformed hosts must be rejected before writing image data.
    mismatch = blank(w, 'mirror')
    start, span, root, data = geometry(mismatch)
    mismatch[start+span+511] ^= 0x10
    short = blank(w, 'short')
    struct.pack_into('<H', short, 22, 11)
    usb.write_bytes(mismatch)
    sd.write_bytes(partition(short))
    before = sd.read_bytes()
    boot(w, lab, usb, [
        ('dup /create e: usb0:/bad.dsk', 'Cannot create image'),
        ('dup /create e: sd0:/bad.dsk', 'Cannot create image'), BIG],
        sd=sd, selector=HIGH, timeout=90)
    check(usb.read_bytes() == mismatch and sd.read_bytes() == before, 'invalid host written')
    print('PASS disagreement at packed sector boundary and undersized FAT')

    # A valid floppy, cyclic chain, and bad cluster marker on the same
    # volume. Occupy the rest so a new image can never fit.
    src = blank(w, 'full')
    chain(src, list(range(2,503)))
    chain(src, [503,504])
    for base in (start,start+span):
        table = memoryview(src)[base:base+span]
        link(table, 504, 503)
        for n in range(505,(SIZE-data)//512+2):
            link(table,n,0xff7)
    src[root:root+96] = (row(b'GOOD    DSK', 2, FULL)+row(b'CYCLE   DSK', 503, FULL)
                         +row(b'BAD     DSK', 505, FULL))
    src[data:data+FULL] = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL,b'\xe5')
    usb.write_bytes(src)
    boot(w, lab, usb, [
        ('mount d: usb0:/good.dsk', 'FAT12 image mounted'),
        ('mount d: usb0:/cycle.dsk', 'FAT12 image unavailable'),
        ('mount d: usb0:/bad.dsk', 'FAT12 image unavailable'),
        ('dup /create e: usb0:/full.dsk', 'Not enough free space'),
        ('dir d:', 'CATALOG +104'), ('max62','62 KiB COM passed')],
        selector=LOW, timeout=90)
    check(usb.read_bytes() == src, 'failed operation modified FAT12 media')
    print('PASS cyclic chain, bad link, full volume and retained assignment')


def mixed_widths(w, lab):
    """The smallest FAT16 and largest supported FAT12 both have limit high byte 0Fh."""
    from check_banked_large_usb import sample
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    usb, sd = w/'usb.img', w/'sd.img'
    sample(w, 'Z80HD')
    for bits, count, sectors_per_cluster, path in [(12,4078,4,usb), (16,4085,1,sd)]:
        disk = blank(w, str(bits))
        start, _, _, _ = geometry(disk)
        fat_size = 12 if bits == 12 else 16
        struct.pack_into('<H', disk, 22, fat_size)
        disk[54:62] = f'FAT{bits}   '.encode()
        _, span, root, data = geometry(disk)
        disk[13] = sectors_per_cluster
        chunk = 512*sectors_per_cluster
        total = data+count*chunk
        struct.pack_into('<H', disk, 19, total//512)
        disk[start:] = bytes(total-start)
        table = bytearray(span)
        table[:3] = bytes([disk[21],255,255])
        if bits == 12:
            image = (w/'Z80HD.DSK').read_bytes()
            name = b'Z80HD   DSK'
        else:
            table[3] = 255
            image = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL,b'\xe5')
            name = b'SOURCE  DSK'
        ids = [count+1-i for i in range((len(image)+chunk-1)//chunk)]
        for i, n in enumerate(ids):
            value = ids[i+1] if i+1 < len(ids) else (1 << bits)-1
            if bits == 12:
                link(table,n,value)
            else:
                struct.pack_into('<H',table,n*2,value)
            at = data+(n-2)*chunk
            disk[at:at+chunk] = image[i*chunk:i*chunk+chunk].ljust(chunk,b'X')
        disk[start:root] = table*2
        disk[root:root+32] = row(name,ids[0],len(image))
        path.write_bytes(disk.ljust(16*1024*1024,b'\0'))
    before = [p.read_bytes() for p in (sd,usb)]
    boot(w, lab, usb, [
        ('config /set h hosthd z80hd', 'Drive changed'),
        ('mount h: usb0:/z80hd.dsk', 'FAT12 image mounted'),
        ('mount d: sd0:/source.dsk', 'FAT16 image mounted'),
        ('type h:readme.txt','Z80HD USB test disk'),
        ('dir d:','CATALOG +104'), BIG], sd=sd, selector=HIGH, timeout=180)
    check(before == [p.read_bytes() for p in (sd,usb)], 'unexpected image write')
    print('PASS 4078/4085 clusters, simultaneous fragmented FAT12 hard disk and FAT16 floppy')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    args = parser.parse_args()
    for mode in (HIGH, LOW):
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp), args.lab.resolve(), mode)
    with TemporaryDirectory() as tmp:
        refusals(Path(tmp), args.lab.resolve())
    with TemporaryDirectory() as tmp:
        mixed_widths(Path(tmp), args.lab.resolve())
