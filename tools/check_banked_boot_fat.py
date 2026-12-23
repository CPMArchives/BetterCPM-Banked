"""Probe FAT12, FAT16 and FAT32 alongside private copies of RomWBW Combo slices."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_combo import geometry
from check_banked_geometry import format_card
from check_banked_slices import outside
from check_banked_tpa import HIGH, LOW, BIG
from check_banked_usb import boot, check, ide_header, SIZE

SECTORS = 131072


def exercise(w, lab, combo, kind, unit=2, fault=None, bits=32):
    prefix, stride = geometry(kind)
    ide, usb, sd = w/'session.ide', w/'usb.img', w/'sd.img'
    disk = {2: ide, 4: sd, 5: usb}[unit]
    header = 1024 if unit == 2 else 0
    host = {2: 'ide0', 4: 'sd0', 5: 'usb0'}[unit]
    volume = w/'volume.img'
    sectors = SECTORS
    if bits == 12:
        # Replace the empty reservation on a disposable copy only.
        sectors = 4096
        with volume.open('xb') as f:
            f.truncate(sectors*512)
        subprocess.run(['/sbin/newfs_msdos','-F','12','-c','1','-S','512',
                        '-s',str(sectors),'-h','4','-u','16','-o',
                        str((prefix+64*stride)//512), volume], check=True)
    elif bits == 16:
        with (combo/(kind+'_combo.img')).open('rb') as src:
            src.seek(466)
            part, base, sectors = struct.unpack('<B3xII', src.read(12))
        check((part, base, sectors) == (6, (prefix + 64*stride)//512, 786432),
              'expected Combo FAT16 partition')
        with volume.open('xb') as f:
            f.truncate(sectors*512)
        subprocess.run(['/sbin/newfs_msdos', '-F', '16', '-c', '16', '-S', '512',
                        '-s', str(sectors), '-h', '4', '-u', '16', '-o', str(base),
                        str(volume)], check=True)
    else:
        format_card(volume, sectors, 1)
    # newfs_msdos can round the BPB total down from the requested size.
    with volume.open('rb') as f:
        f.seek(32)
        total, = struct.unpack('<I', f.read(4))
    length = total-1 if fault == 'short' else sectors
    start = (prefix + 64*stride)//512
    # Keep the supplied FAT16 entry on the modern image. The short
    # Combo download contains the MBR and six slices only.
    slot = 466
    if bits == 32 and kind == 'hd1k' and fault != 'native':
        start += 786432
        slot += 16
    if fault == 'native':
        start -= 1
    with ide.open('wb') as f:
        count = 128 if header else 1
        f.write(ide_header(bytes(SIZE), count))
        f.truncate(1024 + count*SIZE)
    if disk != usb:
        usb.write_bytes(bytes(1<<20))
    with disk.open('r+b' if header else 'w+b') as f:
        f.seek(header)
        f.write((combo/(kind+'_combo.img')).read_bytes())
        check(f.tell() == header+prefix+6*stride, 'expected six Combo slices')
        f.write((lab/(kind+'_banked.img')).read_bytes())
        if bits != 16:
            f.seek(header+slot)
            f.write(struct.pack('<B3xII', 1 if bits == 12 else 12, start, length))
        if fault == 'overlap':
            f.seek(header+498)
            f.write(struct.pack('<B3xII', 6, start+100, 100))
        pos = header + start*512
        f.seek(pos)
        with volume.open('rb') as src:
            shutil.copyfileobj(src, f)
        for n in ((0, 6) if bits == 32 else ()):
            f.seek(pos+n*512+28)
            f.write(struct.pack('<I', start))
        f.seek(pos+sectors*512)
        # The lab SDSC adapter reports capacity in 256 KiB increments.
        f.write(b'G'*(256*1024))

    def session(actions, selector):
        def guarded():
            # STARTUP.SUB creates a temporary submit file on A:. Capture
            # the entire non-FAT region at the first prompt, before CONFIG.
            def snapshot():
                return outside(disk, pos, pos if fault else pos+sectors*512)
            before = snapshot()
            yield from actions
            check(snapshot() == before, 'unexpected write outside permitted region')
        boot(w, lab, usb, guarded(), selector=selector, sd=sd if unit == 4 else None,
             boot_unit=f'{unit}.6', timeout=420 if unit == 4 else 150)

    setup = ('config /set k host ibm3740', 'Drive changed')
    create = f'dup /create k: {host}:/test.dsk'
    if fault:
        session([setup, (create, 'Cannot create image'), BIG], HIGH)
        print('PASS rejected', fault, kind)
        return
    session([BIG, ('mount /hosts', f'HD0{unit} +{host.upper()}:/'), setup,
             (create, 'Image created'),
             (f'mount /dir {host}:/', r'TEST\.DSK +256256'),
             (f'mount k: hd0{unit}:/test.dsk', f'FAT{bits} image mounted read/write'),
             ('pip k:=a:ver.com[ov]', ''), ('dir k:', 'VER +COM')], HIGH)
    session([('max62', '62 KiB COM passed'), setup,
             (f'mount k: {host}:/test.dsk', f'FAT{bits} image mounted read/write'),
             ('dir k:', 'VER +COM'), ('pip k:copy.com=a:ver.com[ov]', ''),
             ('dir k:', 'COPY +COM')], LOW)
    with disk.open('rb') as f:
        f.seek(pos)
        with volume.open('wb') as out:
            for _ in range(sectors//2048):
                out.write(f.read(1<<20))
    subprocess.run(['/sbin/fsck_msdos', '-n', volume], check=True)
    print('PASS', kind, host, f'boot slice 6 and FAT{bits}, both TPAs')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('lab', type=Path)
    p.add_argument('combo', type=Path)
    p.add_argument('--unit', type=int, choices=(2, 4, 5),
                   help='restrict to IDE0 (2), SD0 (4) or USB0 (5)')
    p.add_argument('--bits', type=int, choices=(12,16,32), default=32)
    args = p.parse_args()
    for case in [('hd1k', 2), ('hd512', 2), ('hd1k', 4), ('hd512', 5),
                 ('hd1k', 2, 'native'), ('hd512', 2, 'native'),
                 ('hd1k', 2, 'overlap'), ('hd1k', 2, 'short')]:
        if args.bits != 32 and len(case) > 2:
            continue
        if args.unit is not None and args.unit != case[1]:
            continue
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp), args.lab.resolve(), args.combo.resolve(), *case, bits=args.bits)
