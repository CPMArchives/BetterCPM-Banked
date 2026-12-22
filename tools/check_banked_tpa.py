"""Verify both TPA limits and live storage on disposable boot disks."""
import argparse
import binascii
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from check_banked_large_usb import sample, large_base
from check_banked_linear import session
from check_banked_usb import boot, check, add_pin_probe

BIG = ('big', 'PASS 64512 through FCFFh')
OVER = ('over', 'FILE WILL NOT FIT')
HIGH = (b'\r', '63K / qualified RCZ80')
LOW = (b'6', '62K / manual')
SAVED = ('config /save', 'Drive assignments saved')
STAT = ('stat mem', '64512 bytes')


def linear(w, lab):
    os.environ.pop('CPMSIM_WRITABLE', None)
    images = w/'disks/images'
    images.mkdir(parents=True)
    shutil.copyfile(lab/'disks/drivea.dsk', w/'disks/drivea.dsk')
    sample(images, 'Z80HDB')
    session(lab/'cpmsim', w, [
        STAT, BIG, OVER, ('config /set m ram', 'Drive changed'),
        ('dir m:', '248K FREE'), ('pip m:big.com=a:big.com[ov]', ''),
        ('m:big', BIG[1]), ('config /set h hosthd z80hdb', 'Drive changed'),
        ('mount h: z80hdb.dsk /ro', 'mounted read-only'),
        ('type h:readme.txt', 'Z80HDB USB test disk'),
        ('pip h:=a:banked.txt', 'DESTINATION DRIVE IS R/O'), BIG])
    print('PASS linear cpmsim, 63 KiB limit, RAM256 and 512 MiB read-only volume', flush=True)


def reserved(disk):
    with disk.open('rb') as f:
        f.seek(1024)
        return [f.read(512) for _ in range(256)]


def snapshot(before, disk, start, commit):
    after = reserved(disk)
    changes = [i for i in range(256) if before[i] != after[i]]
    check(changes == [*range(start, start+4), commit], f'unexpected sector changes {changes}')
    entry = after[commit]
    check(entry[:4] == b'BDM1' and
          binascii.crc_hqx(entry[:510], 65535) == int.from_bytes(entry[510:], 'little'),
          'invalid CONFIG record')
    data = b''.join(after[start:start+4])
    check(binascii.crc_hqx(data, 65535) == int.from_bytes(entry[221:223], 'little'),
          'invalid saved format definitions')
    return after


def romwbw(w, lab):
    ide, usb = w/'session.ide', w/'usb.img'
    shutil.copyfile(lab/'Banked-USB.ide', ide)
    shutil.copyfile(lab/'Banked-USB.img', usb)
    add_pin_probe(w, 'large-tail.mac')
    before = reserved(ide)
    boot(w, lab, usb, [STAT, BIG, OVER,
        ('config /set m ram', 'Drive changed'),
        ('config /set h hosthd z80hdb', 'Drive changed'), SAVED,
        ('mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'),
        ('pin', 'Last record updated'),
        ('pip m:big.com=a:big.com[ov]', ''), ('m:big', BIG[1])],
        selector=HIGH, timeout=180)
    with usb.open('rb') as f:
        _, sector = large_base(f)
        f.seek(sector*512 + (512 << 20) - 16384)
        data = b''.join(bytes([i])*128 for i in range(127)) + b'Z'*128
        check(f.read(len(data)) == data, 'wrong final allocation block')
    saved = snapshot(before, ide, 27, 41)
    print('PASS RC2014 63 KiB, RAM256 and complete final block', flush=True)
    boot(w, lab, usb, [('stat mem', '63488 bytes'), ('max62', '62 KiB COM passed'),
        ('over62', OVER[1]), ('big', OVER[1]), ('config /show', 'M: +RAM256'),
        ('config /swap m n', 'Drive'), SAVED,
        ('mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'),
        ('type h:readme.txt', 'Z80HDB USB test disk')], selector=LOW, timeout=180)
    snapshot(saved, ide, 31, 42)
    boot(w, lab, usb, [('config /show', 'N: +RAM256'), BIG, OVER,
                       ('cold', ''), STAT, BIG], selector=HIGH)
    print('PASS 63/62/63 KiB switching, limits, cold restart and saved CONFIG sectors')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    parser.add_argument('--only', choices=('linear', 'romwbw'))
    args = parser.parse_args()
    for test in (linear, romwbw):
        if args.only in (None, test.__name__):
            with TemporaryDirectory() as tmp:
                test(Path(tmp), args.lab.resolve())
