"""Exercise guest DUP /CREATE on private USB copies. No host image is edited."""
import argparse
import os
import shutil
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check_banked_usb import (DATA, FULL, START, boot, check, digest, extract_ibm,
                              library, read_image)
from check_banked_large_usb import ROOT, sample, select_fdf

CLUSTERS = (1228800 - DATA) // 16
FAT_BYTES = 600 * 512


def address(cluster):
    return (START + DATA + (cluster - 2) * 16) * 512


def inspect(usb, folder, name, length, *, blank=True, quick=None):
    """Independently check both FATs, FSInfo, exact allocation, size and fill."""
    with usb.open('rb') as f:
        f.seek((START + 32) * 512)
        fat = f.read(FAT_BYTES)
        check(fat == f.read(FAT_BYTES), 'FAT copies differ')
        free = sum(v == 0 for (v,) in struct.iter_unpack('<I',fat[8:4*(CLUSTERS+2)]))
        for info in (1,7):
            f.seek((START+info)*512+488)
            check(int.from_bytes(f.read(4),'little') == free, 'FSInfo free count')
        f.seek(address(folder))
        data = f.read(8192)
        rows = [data[i:i+32] for i in range(0,len(data),32) if data[i:i+11] == name]
        check(len(rows) == 1, 'missing or duplicate '+repr(name))
        row = rows[0]
        check(row[11] == 32 and int.from_bytes(row[28:],'little') == length, 'entry attributes or size')
        start = (int.from_bytes(row[20:22],'little')<<16) + int.from_bytes(row[26:28],'little')
        count = (length + 8191) // 8192
        check(2 <= start and start + count <= CLUSTERS+2, 'allocation outside partition')
        for n in range(start,start+count):
            link, = struct.unpack_from('<I',fat,n*4)
            check(link == (n+1 if n+1 < start+count else 0xfffffff), 'bad FAT link')
        f.seek(address(start))
        if quick:
            if quick == 'IBM3740':
                records = [52 + (i*6)%26 + i//13 for i in range(16)]
            else:
                layout = select_fdf(ROOT/'metadata/DISK.FDF',quick)
                records = range(layout.reserved_records, layout.reserved_records+(layout.drm+1)//4)
                if layout.cylinders:
                    order = layout.raw_record_map()
                    records = [i//layout.spt*layout.spt + order[i%layout.spt] for i in records]
            blocks = {}
            for r in records:
                block, offset = divmod(128*r,8192)
                blocks.setdefault(block,bytearray(8192))[offset:offset+128] = b'\xe5'*128
            empty = bytes(8192)
            for i in range(count):
                check(f.read(8192) == blocks.get(i,empty), f'{quick} bad quick fill at cluster {i}')
        elif blank:
            for _ in range(count):
                check(f.read(8192) == b'\xe5'*8192, 'incomplete E5 fill')
        else:
            return f.read(length)


def fsck(w, usb):
    with usb.open('rb') as src, (w/'result.fat').open('wb') as dst:
        src.seek(START*512)
        shutil.copyfileobj(src,dst,1<<20)
    subprocess.run(['/sbin/fsck_msdos','-n',w/'result.fat'],check=True)


def refused(w,lab,usb,actions):
    before = digest(usb)
    trace = w/'refusal.trace'
    trace.unlink(missing_ok=True)
    with patch.dict(os.environ, RC2014_USB_TRACE=str(trace)):
        boot(w,lab,usb,actions,timeout=90)
    check(before == digest(usb), 'refusal changed USB')
    check(trace.exists() and not any(line.startswith('W') for line in trace.read_text().splitlines()),
          'unexpected USB write during preflight')


def qualify(w, lab):
    source = w/'source'
    source.mkdir()
    shutil.copyfile(lab/'SIGM/SIGMV104.DSK',source/'SIGMV104.DSK')
    (source/'WORK.DSK').write_bytes(b'\xe5'*FULL)
    usb = w/'usb.img'
    library(w,source,usb)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
    # The two files straddle cluster 65536. More than 512 MiB is free
    # in total but neither gap can accommodate a 65536-cluster run.
    refused(w,lab,usb,[
        ('dup /format a:','active virtual image'),
        ('dup /create e: usb0:/sigm/a.dsk /fullx','DUP /CREATE E:'),
        ('dup /create a: usb0:/sigm/n.dsk','configured virtual drive'),
        ('dup /create e: usb0:/sigm/work.dsk','Name already exists'),
        ('dup /create e: usb0:/missing/n.dsk','Folder not found'),
        ('dup /create e: usb0:/sigm/abcdefghi.dsk','DUP /CREATE E:'),
        ('dup /create e: usb0:/sigm/n.txt','DUP /CREATE E:'),
        ('config /set h usbhd z80hdb','Drive changed'),
        ('dup /create h: usb0:/sigm/big.dsk','Free space is fragmented')])

    def exercise():
        yield 'mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'
        yield 'mount e: usb0:/sigm/work.dsk','mounted read/write'
        yield 'dup /create e: usb0:/sigm/new.dsk','Image created'
        inspect(usb,7,b'NEW     DSK',FULL,quick='IBM3740')
        yield 'config /show',r'E: +IBM3740 +250 KiB +USB0 +/SIGM/WORK.DSK'
        yield 'mount /dir usb0:/sigm/',r'NEW\.DSK +256256'
        yield 'mount e: /u','offline'
        yield 'mount e: usb0:/sigm/new.dsk','mounted read/write'
        yield 'dir e:','NO FILE'
        yield 'pip e:=d:zcpr2.idx[ov]',''
        yield 'mount e: /u','offline'
        yield 'mount e: usb0:/sigm/new.dsk','mounted read/write'
        yield 'dir e:','ZCPR2 +IDX'
        yield 'mount e: /u','offline'
        yield 'mount d: /u','offline'
        yield 'big','62 KiB COM passed'

    boot(w,lab,usb,exercise(),timeout=90)
    data = inspect(usb,7,b'NEW     DSK',FULL,blank=False)
    with usb.open('rb') as f:
        src,_ = read_image(f,b'SIGMV104DSK')
        old,_ = read_image(f,b'WORK    DSK')
        check(old == b'\xe5'*FULL, 'previous mount changed')
        check(src == (source/'SIGMV104.DSK').read_bytes().ljust(FULL,b'\xe5'), 'SIG/M changed')
        check(extract_ibm(src,b'ZCPR2   IDX') == extract_ibm(data,b'ZCPR2   IDX'), 'copy mismatch')
    refused(w,lab,usb,[('dup /create e: usb0:/sigm/new.dsk','Name already exists')])
    def formatting():
        yield 'dup /create e: usb0:/sigm/all.dsk /full','Image created'
        inspect(usb,7,b'ALL     DSK',FULL)
        yield 'mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'
        yield 'dir d:','CATALOG +104'
        yield 'dup /format d:', [('Type Y to confirm','N'),('Cancelled','')]
        with usb.open('rb') as f:
            check(read_image(f,b'SIGMV104DSK')[0] == src,'cancel changed image')
        yield 'dup /format d:', [('Type Y to confirm','Y'),('Image formatted','')]
        yield 'dir d:','NO FILE'
        expected = bytearray(src)
        for i in range(16):
            pos = (52 + (i*6)%26 + i//13)*128
            expected[pos:pos+128] = b'\xe5'*128
        with usb.open('rb') as f:
            check(read_image(f,b'SIGMV104DSK')[0] == expected,'directory masks')
        yield 'dup /format d: /full', [('Erase entire image','Y'),('Image formatted','')]
        with usb.open('rb') as f:
            check(read_image(f,b'SIGMV104DSK')[0] == b'\xe5'*FULL,'full format')
        yield 'big','62 KiB COM passed'
    boot(w,lab,usb,formatting(),timeout=90)
    fsck(w,usb)
    # Test an unrelated mirror mismatch and insufficient total capacity
    # on copies of the fixture. Leave stale FSInfo hints deliberately.
    with usb.open('r+b') as f:
        f.seek((START+632)*512+4*70000)
        f.write(b'\xff\xff\xff\x0f')
    refused(w,lab,usb,[('dup /create e: usb0:/new.dsk','Cannot create image')])
    with usb.open('r+b') as f:
        for offset in (32,632):
            f.seek((START+offset)*512+4*8)
            f.write(b'\xf7\xff\xff\x0f'*(CLUSTERS-6))
    refused(w,lab,usb,[('dup /create e: usb0:/new.dsk','Not enough free space')])
    print('PASS create, browse, copy, remount, FAT checks, refusals and 62 KiB')


def directory_edges(w,lab):
    source = w/'source'
    source.mkdir()
    sample(source,'Z80HD')
    usb = w/'edge.img'
    library(w,source,usb)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
    with usb.open('r+b') as f:
        # Leave stale bytes immediately beyond the root's end marker.
        f.seek(address(2)+64)
        f.write(b'GHOST   DSK '+bytes(20))
        f.seek(address(7))
        f.write((b'DUMMY   TXT '+bytes(20))*256)
    refused(w,lab,usb,[
        ('dup /create d: usb0:/sigm/no.dsk','No free directory slot'),
        ('dup /create d: usb0:/../no.dsk','DUP /CREATE E:'),
        ('dup /create d: usb1:/try.dsk','Cannot create image')])
    boot(w,lab,usb,[
        ('dup /help','/CREATE'),
        ('dup /create d: usb0:/good.dsk','Image created'),
        ('mount /dir','GOOD.DSK'),
        ('dup /format d:','active virtual image'),
        ('big','62 KiB COM passed')],timeout=90)
    inspect(usb,2,b'GOOD    DSK',FULL,quick='IBM3740')
    check(b'GHOST.DSK' not in (w/'console.log').read_bytes(),'stale directory entry exposed')
    print('PASS full folder, syntax, help, end marker and offline /FORMAT')


def sizes(w,lab,large):
    source = w/'source'
    source.mkdir()
    sample(source,'Z80HD')
    usb = w/'usb.img'
    library(w,source,usb)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')

    def exercise():
        for name in (['Z80HDB'] if large else ['MMI008','Z80HD','HD1K','HD512']):
            kind = 'usb0' if name == 'MMI008' else 'usbhd'
            path = f'usb0:/{name}.dsk'
            yield f'config /set e {kind} {name}','Drive changed'
            yield f'dup /create e: {path}','Image created'
            length = select_fdf(ROOT/'metadata/DISK.FDF',name).image_bytes
            inspect(usb,2,name.ljust(8).encode()+b'DSK',length,quick=name)
            yield 'config /show',rf'E: +{name} .*HOST +Empty'
            yield f'mount e: {path}','mounted read/write'
            yield 'dir e:','NO FILE'
            yield 'dup /format e:', [('Type Y to confirm','Y'),('Image formatted','')]
            yield 'dir e:','NO FILE'
            inspect(usb,2,name.ljust(8).encode()+b'DSK',length,quick=name)
            if name == 'Z80HD':
                yield 'dup /format e: /full', [('Erase entire image','Y'),('Image formatted','')]
                inspect(usb,2,b'Z80HD   DSK',length)
            yield 'mount e: /u','offline'
        yield 'big','62 KiB COM passed'

    boot(w,lab,usb,exercise(),timeout=2400 if large else 120)
    fsck(w,usb)
    print('PASS blank images and independent FAT checks')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--folders',action='store_true',help='exercise FAT directory boundaries')
    mode.add_argument('--sizes',action='store_true')
    mode.add_argument('--large',action='store_true',help='quick 512 MiB creation and readback')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        if args.folders:
            directory_edges(Path(tmp),args.lab.resolve())
        elif args.sizes or args.large:
            sizes(Path(tmp),args.lab.resolve(),args.large)
        else:
            qualify(Path(tmp),args.lab.resolve())
