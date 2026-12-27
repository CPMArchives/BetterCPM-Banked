"""Audit both 63K fixed slots and run the linear allocator on a private IMSAI disk."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from banked_mms import module
from check_banked_calls import assemble, check
from check_imsai_banked import SRC, TRACK
from test_imsai_system import Terminal


def binding(name, source):
    check(name == 'fixed', 'unexpected component')
    for old, new in [('PORTM EQU 21', 'PORTM EQU 64'), ('META EQU 15', 'META EQU 7')]:
        check(source.count(old) == 1, 'linear kernel binding changed')
        source = source.replace(old, new)
    return source


def fallback(image, simulator, work):
    from shutil import copyfile
    from check_banked_linear import session
    (work/'disks/images').mkdir(parents=True)
    copyfile(image, work/'disks/drivea.dsk')
    big = ('big', '62 KiB COM passed')
    session(simulator, work, [('stat mem', '63488 bytes'), big,
                              ('over', 'FILE WILL NOT FIT'), big])
    print('cpmsim 62 KiB PASS')


def audit(images, simulator, work):
    for rc, filename in [(False, 'disks/drivea.dsk'), (True, 'Banked-USB.ide')]:
        fixed = module(work, 'mms' if rc else 'fixed', 0x5600, rc=rc)[0]
        with (images/filename).open('rb') as disk:
            disk.seek(0xd580 + (1024 if rc else 0))
            check(len(fixed) <= 512 and disk.read(512) == fixed.ljust(512, b'Z'),
                  'fixed slot overflow or mismatch: '+filename)
        print(filename, len(fixed), 'bytes verified')

    kernel = module(work, 'fixed', 0x5600, transform=binding)[0]
    check(len(kernel) == 512, 'review kernel size and probe copy length')
    probe = (SRC/'banked/imsai/allocator-probe.mac').read_text()
    code, labels = assemble(work, 'z80asm', 'test', probe, 0x1000)
    check(labels['PAYLOAD'] == 0x1000+len(code), 'kernel offset')
    packet = code + kernel
    count = (len(packet)+127)//128
    check(count <= 22, 'first track overflow')
    boot = (SRC/'platform/imsai/boot.mac').read_text()
    check(boot.count('LD D,4') == 1, 'bootstrap changed')
    sector = assemble(work, 'z80asm', 'boot', boot.replace('LD D,4', f'LD D,{count}'), 0)[0]
    check(len(sector) == 128, 'boot size')
    disks = work/'disks'
    disks.mkdir()
    (disks/'disk.map').write_text('drivea.dsk\n#\n#\n#\n')
    disk = (sector.ljust(512, bytes(1))+packet).ljust(77*TRACK, b'\xe5')
    image = disks/'drivea.dsk'
    image.write_bytes(disk)
    (work/'system.conf').write_text(
        'sio1a_baud_rate 0\nsio1a_upper_case 0\nsio1a_strip_parity 0\n'
        'sio1a_drop_nulls 0\n[MEMORY 1]\nram 0,256\n'
        'rom 0xd8,8,mpu-a-rom.hex\nboot 0xd800\n')
    term = Terminal(simulator, work)
    try:
        term.expect('KERNEL OK', 10)
    finally:
        term.close()
    check(image.read_bytes() == disk, 'unexpected write')
    print('IMSAI isolated fixed kernel', len(kernel), 'bytes PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('images', type=Path)
    parser.add_argument('simulator', type=Path)
    parser.add_argument('--fallback', nargs=2, type=Path, metavar=('DISK62', 'CPMSIM'))
    args = parser.parse_args()
    if args.fallback:
        with TemporaryDirectory() as tmp:
            fallback(args.fallback[0], args.fallback[1].resolve(), Path(tmp))
    with TemporaryDirectory() as tmp:
        audit(args.images, args.simulator.resolve(), Path(tmp))
