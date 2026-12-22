"""Exercise RAM256 on disposable copies of both Banked development disks."""
import argparse
from dataclasses import replace
import os
from pathlib import Path
import shutil
import tempfile

from check_banked_hbios_62k import check, volume_fdb
from fdf_v1 import read_fdb, serialize
from check_banked_linear import session
from check_banked_usb import boot


def exercise(run, host):
    ready = r'Your choice: \[ \]\x08\x08'
    report = rf'M: +RAM256 +256 KiB +{host} +RAM disk +Device 12'
    empty = r'248K FREE'
    passed = '62 KiB COM passed'
    disk = 'hosthd' if host == 'MMU' else 'usbhd'
    run([
        (f'config /set n {disk} ram256', 'Incompatible'),
        ('config', [(ready,'C'), ('Physical device','12\r'), (ready,'A'),
                    ('Disable','R'), ('---SELECT FORMAT---',''), (ready,'+'),
                    ('Add which','M'), ('RAM256','A'), ('M +RAM disk 256 KiB',''),
                    (ready,'S'), (rf'12: +M +{host} +RAM disk 256 KiB +RAM disk',''),
                    ('Physical device','\r'), (ready,'\x03')]),
        ('config /show', report),
        ('config /set n ram', 'already assigned'),
        ('config /bind n 12 ram256', 'already assigned'),
        ('config /bind m 12 hd512', 'Incompatible'),
        ('dir m:', empty),
        # Four 31-block files reach sector 511 and cross every bank boundary.
        *((f'pip m:{name}.com=a:big.com[ov]', '') for name in ('one','two','three','four')),
        ('dir m:', '4 FILES, 248K TOTAL, 0K FREE'),
        *((f'm:{name}', passed) for name in ('four','one','two','three')),
        ('config /swap m n', 'Drive changed'),
        ('n:four', passed),
        ('config /swap m n', 'Drive changed'),
        ('config /set m off', 'Drive changed'),
        ('config /bind m 12 ram256', 'Drive changed'),
        ('config /set m ram', 'Drive changed'),
        ('m:one', passed),
        ('config /save', 'Drive assignments saved'),
    ])
    run([('config /show', report), ('dir m:', empty), ('big', passed)])
    print(f'PASS {host} RAM256 editor, isolation, full capacity, swap, cold restart and 62 KiB TPA')


def altered_geometry(disk, run):
    # A well-formed catalogue with a smaller directory must never
    # reinterpret live RAM or drop the previous device on Apply.
    old = volume_fdb()
    forms = [d.format for d in read_fdb(old).descriptors]
    new = serialize(tuple(replace(f, drm=127, al0=192) if f.ident == 'RAM256'
                          else f for f in forms))
    raw = disk.read_bytes()
    check(raw.count(old) == 1 and len(new) == len(old), 'need a stock cpmsim lab disk')
    disk.write_bytes(raw.replace(old, new))
    ready = r'Your choice: \[ \]\x08\x08'
    run([('config /set m ram', 'Incompatible'),
         ('config', [(ready, 'C'), ('Physical device', '12\r'), (ready, 'A'),
                     ('Disable', 'R'), (ready, '+'), ('Add which', 'M'),
                     ('RAM256', 'A'), (ready, 'S'), ('Press ENTER to edit', '\r'),
                     (ready, '\x03'), ('Physical device', '\r'), (ready, '\x03')]),
         ('config /show', 'M: +HD512')])
    print('PASS incompatible RAM geometry rejected by the command and editor')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('linear_lab', type=Path)
    parser.add_argument('rom_lab', type=Path)
    args = parser.parse_args()
    os.environ.pop('CPMSIM_WRITABLE', None)
    linear = args.linear_lab.resolve()
    rom = args.rom_lab.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'disks/images').mkdir(parents=True)
        shutil.copyfile(linear/'disks/drivea.dsk', work/'disks/drivea.dsk')
        exercise(lambda actions: session(linear/'cpmsim', work, actions), 'MMU')
        shutil.copyfile(linear/'disks/drivea.dsk', work/'disks/drivea.dsk')
        altered_geometry(work/'disks/drivea.dsk',
                         lambda actions: session(linear/'cpmsim', work, actions))
        shutil.copyfile(rom/'Banked-USB.ide', work/'session.ide')
        shutil.copyfile(rom/'Banked-USB.img', work/'usb.img')
        exercise(lambda actions: boot(work, rom, work/'usb.img', actions, timeout=60), 'MD0')
