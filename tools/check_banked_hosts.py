"""Qualify RomWBW FAT32 discovery using two disposable HBIOS devices."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_usb import FULL, boot, check, digest, extract_ibm
from check_banked_create import inspect


def blank(card):
    sectors = 550 * 2048
    with card.open('xb') as f:
        f.truncate(sectors * 512)
    subprocess.run(['/sbin/newfs_msdos', '-F', '32', '-c', '16', '-S', '512',
                    '-s', str(sectors), '-h', '4', '-u', '16', '-o', '0', str(card)],
                   check=True)


def qualify(w, lab, *, tpa=62):
    usb, sd = w/'usb.img', w/'sd.img'
    for dest in (usb, sd):
        shutil.copyfile(lab/'Banked-USB.img', dest)
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    original = digest(usb)
    big = ('big', 'PASS 64512 through FCFFh' if tpa == 63 else '62 KiB COM passed')
    mount = ('mount d: usb0:/sigm/sigmv104.dsk', 'USB0 FAT32 image mounted')
    hosts = ('mount /hosts', r'(?s)HD04 +SD0:/.*HD05 +USB0:/')
    boot(w, lab, usb, [
        hosts, mount,
        ('mount e: sd0:/sigm/sigmv104.dsk', 'SD0 FAT32 image mounted'),
        ('dir e:', 'CATALOG +104'),
        ('dup /create e: sd0:/new.dsk', 'Image created'),
        ('mount e: sd0:/new.dsk', 'SD0 FAT32 image mounted'),
        ('config /show', r'(?s)D: +IBM3740 .*USB0 +/SIGM/SIGMV104.DSK.*E: +IBM3740 .*SD0 +/NEW.DSK'),
        ('pip e:=d:zcpr2.idx[ov]', ''),
        ('mount e: /u', 'offline'),
        ('mount e: hd04:/new.dsk', 'SD0 FAT32 image mounted'),
        ('dir e:', 'ZCPR2 +IDX'),
        ('dir d:', 'CATALOG +104'), big], sd=sd, timeout=120)
    src = (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL, b'\xe5')
    dst = inspect(sd, 2, b'NEW     DSK', FULL, blank=False)
    check(extract_ibm(src, b'ZCPR2   IDX') == extract_ibm(dst, b'ZCPR2   IDX'),
          'cross-device copy mismatch')
    print('PASS concurrent mounts at identical LBAs, SD creation, FATs, FSInfo and PIP')
    # Declare a partition one sector larger than the emulated device.
    with sd.open('r+b') as f:
        f.seek(458)
        size, = struct.unpack('<I', f.read(4))
        f.seek(458)
        f.write(struct.pack('<I', size + 1))
    before = digest(sd)
    boot(w, lab, usb, [mount,
        ('mount d: sd0:/new.dsk', 'Assignment unchanged'),
        ('dup /create e: sd0:/bad.dsk', 'Cannot create image'),
        ('dir d:', 'CATALOG +104')], sd=sd)
    check(before == digest(sd), 'invalid partition modified')
    print('PASS out-of-device MBR rejected and previous assignment preserved')
    sd.unlink()
    blank(sd)
    boot(w, lab, usb, [hosts,
        ('dup /create e: sd0:/empty.dsk', 'Image created'),
        ('mount /dir sd0:/', r'EMPTY\.DSK +256256'),
        ('mount e: sd0:/empty.dsk', 'SD0 FAT32 image mounted'),
        ('dir e:', 'NO FILE'), big], sd=sd, timeout=120)
    subprocess.run(['/sbin/fsck_msdos', '-n', str(sd)], check=True)
    check(original == digest(usb), 'USB changed during SD operations')
    print(f'PASS 550 MiB superfloppy, independent filesystem check, USB unchanged, {tpa} KiB')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    parser.add_argument('--tpa', type=int, choices=(62, 63), default=62)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        qualify(Path(tmp), args.lab.resolve(), tpa=args.tpa)
