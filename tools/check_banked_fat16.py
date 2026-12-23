"""Exercise FAT16 fixed roots, nested folders and fragmented image I/O."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_dup import format_drive
from check_banked_large_usb import sample
from check_banked_slices import outside
from check_banked_tpa import HIGH, LOW, BIG
from check_banked_usb import FULL, boot, check, add_pin_probe


def row(name, cluster, size=0):
    return struct.pack('<11sB14xHI', name, 32 if size else 16, cluster, size)


def prepare(path, src, hard):
    # A small volume uses TotSec16. The hard disk requires TotSec32.
    sectors, spc = (600*2048, 32) if hard else (32768, 1)
    with path.open('xb') as f:
        f.truncate(sectors*512)
    subprocess.run(['/sbin/newfs_msdos', '-F', '16', '-c', str(spc), '-S', '512',
                    '-s', str(sectors), '-h', '4', '-u', '16', '-o', '0', str(path)], check=True)
    length = (512<<20) if hard else FULL
    chunk = spc*512
    with path.open('r+b') as f:
        bpb = f.read(512)
        reserved, copies, entries = struct.unpack_from('<HBH', bpb, 14)
        size, = struct.unpack_from('<H', bpb, 22)
        check(copies == 2 and bpb[13] == spc and entries % 16 == 0, 'unexpected BPB')
        root = (reserved+2*size)*512
        data = root+entries*32
        chain = list(range(100, 100+(length+chunk-1)//chunk))
        if hard:
            chain[1], chain[-1] = chain[-1], chain[1]
            chain[255], chain[256] = chain[256], chain[255]
        else:
            chain[1::2] = [x+10000 for x in chain[1::2]]
        for copy in range(2):
            f.seek((reserved+copy*size)*512)
            table = bytearray(f.read(size*512))
            for n, link in zip(chain, chain[1:]+[0xfff8]):
                struct.pack_into('<H', table, 2*n, link)
            if not hard:
                struct.pack_into('<HHH', table, 4, 0xffff, 4, 3)
            f.seek((reserved+copy*size)*512)
            f.write(table)
        # Force the walk to the last fixed-root slot.
        f.seek(root)
        f.write(bytes([229])*32*(entries-1))
        if hard:
            f.write(row(b'Z80HDB  DSK', chain[0], length))
        else:
            f.write(row(b'IMAGES     ', 2))
            f.seek(data)
            f.write(row(b'.          ', 2)+row(b'..         ', 0))
            f.write(row(b'FLOPPY  DSK', chain[0], length)+row(b'CYCLE   DSK', 3, length))
        offsets = [data+(n-2)*chunk for n in chain]
        with src.open('rb') as original:
            for i, pos in enumerate(offsets):
                if hard and 17 <= i < len(chain)-1:
                    continue
                f.seek(pos)
                original.seek(i*chunk)
                f.write(original.read(chunk).ljust(chunk, b'X'))
    return offsets


def exercise(w, lab, selector):
    sd, usb = w/'card.img', w/'disk.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    add_pin_probe(w, 'large-tail.mac')
    sample(w, 'Z80HDB')
    tail = prepare(usb, w/'Z80HDB.DSK', True)[-1]
    floppy = w/'floppy.dsk'
    image = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'\xe5')
    floppy.write_bytes(image)
    offsets = prepare(sd, floppy, False)
    before = [outside(p, 0, 0) for p in (sd, usb)]
    boot(w, lab, usb, [
        ('mount /dir sd0:/images/', r'FLOPPY\.DSK'),
        ('mount d: sd0:/images/floppy.dsk', 'FAT16 image mounted'),
        ('mount d: sd0:/images/cycle.dsk', 'FAT16 image unavailable'),
        ('dir d:', 'CATALOG +104'),
        ('config /set h hosthd z80hdb', 'Drive changed'),
        ('mount h: usb0:/z80hdb.dsk', 'FAT16 image mounted'),
        ('type h:readme.txt', 'Z80HDB USB test disk'),
        ('pin', 'Last record updated'),
        format_drive('d', full=True),
        BIG if selector == HIGH else ('max62', '62 KiB COM passed')],
        sd=sd, selector=selector, timeout=180)
    with usb.open('r+b') as f:
        f.seek(tail)
        check(f.read(16384) == b''.join(bytes([i])*128 for i in range(127))+b'Z'*128,
              'final allocation block')
        f.seek(tail+16384-128)
        f.write(bytes([127])*128)
    with sd.open('r+b') as f:
        for i, pos in enumerate(offsets):
            original = image[i*512:i*512+512]
            f.seek(pos)
            check(f.read(512) == (b'\xe5'*len(original)).ljust(512, b'X'), f'floppy cluster {i}')
            f.seek(pos)
            f.write(original)
    check(before == [outside(p, 0, 0) for p in (sd, usb)], 'unexpected FAT16 write')
    print('PASS', selector[1], 'FAT16 fragmented floppy and 512 MiB hard disk')


def mixed(w, lab):
    """Allocate across a FAT16 sector boundary while FAT32 is also mounted."""
    from check_banked_usb import extract_ibm
    usb, sd = w/'usb.img', w/'sd.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    shutil.copyfile(lab/'Banked-USB.img', usb)
    before = outside(usb, 0, 0)
    with sd.open('xb') as f:
        f.truncate(32768*512)
    subprocess.run(['/sbin/newfs_msdos', '-F', '16', '-c', '1', '-S', '512',
                    '-s', '32768', '-h', '4', '-u', '16', '-o', '0', sd], check=True)
    boot(w, lab, usb, [
        ('mount d: usb0:/sigm/sigmv104.dsk', 'FAT32 image mounted'),
        ('dup /create e: sd0:/wide.dsk', 'Image created'),
        ('mount e: sd0:/wide.dsk', 'FAT16 image mounted'),
        ('pip e:=d:zcpr2.idx[ov]', ''), ('dir e:', 'ZCPR2 +IDX'), BIG],
        sd=sd, selector=HIGH, timeout=180)
    check(outside(usb, 0, 0) == before, 'source volume changed')
    disk = sd.read_bytes()
    reserved, copies, entries = struct.unpack_from('<HBH', disk, 14)
    size, = struct.unpack_from('<H', disk, 22)
    start, span = reserved*512, size*512
    root = start+copies*span
    check(copies == 2 and disk[start:start+span] == disk[start+span:root], 'FAT mirrors')
    entry = next(disk[p:p+32] for p in range(root, root+32*entries, 32)
                 if disk[p:p+11] == b'WIDE    DSK')
    first, length = struct.unpack_from('<HI', entry, 26)
    count = (length+511)//512
    check(length == FULL and count == 501 and first >= 2, 'creation geometry')
    links = struct.unpack_from(f'<{count}H', disk, start+first*2)
    check(links[:-1] == tuple(range(first+1, first+count)) and links[-1] >= 0xfff8,
          'broken FAT16 links')
    offset = root+32*entries+(first-2)*512
    name = b'ZCPR2   IDX'
    check(extract_ibm(disk[offset:offset+length], name) ==
          extract_ibm((lab/'SIGM/SIGMV104.DSK').read_bytes(), name), 'mixed copy')
    subprocess.run(['/sbin/fsck_msdos', '-n', sd], check=True)
    print('PASS FAT32 to FAT16 copy and 501-cluster image creation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    args = parser.parse_args()
    for mode in (HIGH, LOW):
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp), args.lab.resolve(), mode)
    with TemporaryDirectory() as tmp:
        mixed(Path(tmp), args.lab.resolve())
