"""Exercise noncontiguous FAT32 image chains on disposable RC2014 media."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_dup import format_drive, VERIFY
from check_banked_geometry import format_card
from check_banked_large_usb import large_base
from check_banked_tpa import HIGH, LOW, BIG
from check_banked_usb import START, FULL, boot, check, add_pin_probe, digest, extract_ibm, SIZE


def floppy(card, image):
    # One sector per cluster. Alternate between two distant runs, crossing
    # the 16-bit cluster boundary on every link, including the partial tail.
    reserved, size, data = format_card(card, 131072, 1)
    with card.open('r+b') as f:
        f.seek(44)
        check(struct.unpack('<I', f.read(4))[0] == 2, 'SD root cluster')
        chain = [100 + i//2 + (i%2)*70000 for i in range((FULL+511)//512)]
        f.seek(data*512)
        f.write(struct.pack('<11sB14xHI', b'SIGMV104DSK', 32, chain[0], FULL))
        # A cycle with the same advertised length must leave D: intact.
        f.write(struct.pack('<11sB14xHI', b'CYCLE   DSK', 32, 500, FULL))
        for j in range(2):
            f.seek((reserved + j*size)*512 + 4*500)
            f.write(struct.pack('<II', 501, 500))
        offsets = []
        for i, (cluster, link) in enumerate(zip(chain, chain[1:] + [0xfffffff])):
            for j in range(2):
                f.seek((reserved + j*size)*512 + 4*cluster)
                f.write(struct.pack('<I', link))
            offsets.append((data + cluster-2)*512)
            f.seek(offsets[-1])
            f.write(image[i*512:i*512+512].ljust(512, b'X'))
    return offsets


def hard(usb):
    with usb.open('r+b') as f:
        start, base = large_base(f)
        chain = list(range(start, start+65536))
        def offset(i):
            return base*512 + (i-start)*8192
        # Include jumps inside and precisely between 512-cluster groups.
        for a, b in [(1, 511), (512, 2000), (65534, 1023), (65535, 6000)]:
            x, y = offset(chain[a]), offset(chain[b])
            f.seek(x)
            left = f.read(8192)
            f.seek(y)
            right = f.read(8192)
            f.seek(x)
            f.write(right)
            f.seek(y)
            f.write(left)
            chain[a], chain[b] = chain[b], chain[a]
        links = [0]*len(chain)
        for n, link in zip(chain, chain[1:] + [0xfffffff]):
            links[n-start] = link
        for fat in (32, 632):
            f.seek((START+fat)*512 + 4*start)
            f.write(struct.pack('<65536I', *links))
        return [offset(i) for i in chain[-2:]]


def qualify(w, lab, selector):
    usb, sd = w/'usb.img', w/'sd.img'
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    shutil.copyfile(lab/'Banked-USB.img', usb)
    add_pin_probe(w, 'large-tail.mac')
    tail = hard(usb)
    image = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'\xe5')
    offsets = floppy(sd, image)
    before = digest(usb), digest(sd)
    boot(w, lab, usb, [
        ('mount d: sd0:/sigmv104.dsk', 'mounted read/write'),
        ('mount d: sd0:/cycle.dsk', 'FAT32 image unavailable'),
        ('dir d:', 'CATALOG +104'),
        ('config /set h hosthd z80hdb', 'Drive changed'),
        ('mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'),
        ('type h:readme.txt', 'Z80HDB USB test disk'),
        ('pip b:=d:z2con.ws[ov]', ''),
        ('dup /verify d:', VERIFY),
        ('pin', 'Last record updated'),
        format_drive('d', full=True),
        BIG if selector == HIGH else ('max62', '62 KiB COM passed')],
        sd=sd, selector=selector, timeout=300)
    with usb.open('r+b') as f:
        block = bytearray()
        for pos in tail:
            f.seek(pos)
            block.extend(f.read(8192))
        check(block == b''.join(bytes([i])*128 for i in range(127)) + b'Z'*128,
              'fragmented final allocation block')
        f.seek(tail[-1]+8192-128)
        f.write(bytes([127])*128)
    with (w/'session.ide').open('rb') as f:
        f.seek(1024 + SIZE)
        (w/'slice.img').write_bytes(f.read(SIZE))
    subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw',
                    'slice.img', '0:z2con.ws', 'copy.ws'], cwd=w, check=True)
    check((w/'copy.ws').read_bytes() == extract_ibm(image, b'Z2CON   WS ', 960),
          'fragmented CP/M file read')
    with sd.open('r+b') as f:
        for i, pos in enumerate(offsets):
            original = image[i*512:i*512+512]
            f.seek(pos)
            check(f.read(512) == (b'\xe5'*len(original)).ljust(512, b'X'), f'floppy cluster {i}')
            f.seek(pos)
            f.write(original)
    check((digest(usb), digest(sd)) == before, 'unintended changes outside target data')
    print('PASS', selector[1], 'fragmented IBM3740 and Z80HDB, host verification')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    args = parser.parse_args()
    for choice in (HIGH, LOW):
        with TemporaryDirectory() as folder:
            qualify(Path(folder), args.lab.resolve(), choice)
