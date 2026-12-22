"""Boot raw media from SD and USB with no usable IDE system sectors."""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from check_banked_usb import boot, check, digest
from check_banked_tpa import BIG, HIGH, SAVED


def exercise(lab, work, unit):
    raw = lab/'Banked-Boot.img'
    check(digest(raw) == (lab/'SHA256SUMS').read_text().split()[0], 'boot checksum')
    ide = work/'session.ide'
    with (lab/'Banked-USB.ide').open('rb') as src, ide.open('xb') as dst:
        dst.write(src.read(1024))
        dst.truncate(raw.stat().st_size+1024)
    original = digest(ide)
    media = work/'boot.img'
    shutil.copyfile(raw, media)
    usb = media
    sd = None
    if unit == 4:
        sd = media
        usb = work/'blank.img'
        usb.write_bytes(bytes(1024*1024))
    with media.open("rb") as src:
        before = src.read(256*512)
    boot(work, lab, usb, [BIG, ('config /set m ram', 'Drive changed'), SAVED],
         sd=sd, selector=HIGH, timeout=300, boot_unit=unit)
    check(digest(ide) == original, 'unexpected IDE write')
    check(f'Booting Disk Unit {unit}, Slice 0'.encode() in (work/'console.log').read_bytes(),
          'wrong boot unit')
    with media.open('rb') as src:
        after = [src.read(512) for _ in range(256)]
    prior = [before[i:i+512] for i in range(0, len(before), 512)]
    check([i for i in range(256) if prior[i] != after[i]] == [27,28,29,30,41],
          'unexpected boot device CONFIG sectors')
    print('PASS raw boot, BIG and CONFIG SAVE on unit', unit, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    parser.add_argument('--unit', type=int, nargs='+', choices=[4,5], default=[5,4])
    args = parser.parse_args()
    for unit in args.unit:
        with TemporaryDirectory() as d:
            exercise(args.lab.resolve(), Path(d), unit)
