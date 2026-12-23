"""Use the stock RCZ80_std ROM utility on private FAT12 and FAT16 media (macOS)."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_usb import boot, check
from check_banked_tpa import LOW, HIGH


def blank(path, bits, sectors):
    with path.open('xb') as out:
        out.truncate(512*sectors)
    subprocess.run(['/sbin/newfs_msdos', '-F', str(bits), '-c', '8', '-S', '512',
                    '-s', str(sectors), '-h', '4', '-u', '16', '-o', '0', str(path)], check=True)
    with path.open('rb') as f:
        b = f.read(512)
    reserved, copies, entries = struct.unpack_from('<HBH', b, 14)
    size = int.from_bytes(b[22:24], 'little')
    count = (sectors-reserved-copies*size-(entries+15)//16)//b[13]
    check((0 < count < 4085 if bits == 12 else 4085 <= count < 65525), 'bad FAT fixture')


def exercise(lab, w):
    usb, sd = w/'usb.img', w/'sd.img'
    blank(usb,12,16384)
    blank(sd,16,131072)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
    for selector, letter in [(HIGH,'H'), (LOW,'L')]:
        actions = [('assign c:=md1:', 'C:=MD1:0')]
        for unit,host in [(5,'usb0'),(4,'sd0')]:
            name = f'{letter}{unit}.COM'
            actions.extend([
                (f'c:fat copy a:ver.com {unit}:/{name}', r'1 File\(s\) Copied'),
                (f'c:fat dir {unit}:/', name),
                (f'c:fat copy {unit}:/{name} a:{name}',r'1 File\(s\) Copied'),
                (f'mount /dir {host}:/', 'image unavailable' if unit == 5 else 'No disk images or folders'),
            ])
        boot(w,lab,usb,actions,timeout=75,sd=sd,selector=selector)
        print('PASS',selector[1],'ROM FAT.COM FAT12 and FAT16, native FAT12 rejection and FAT16 browse',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    with TemporaryDirectory() as folder:
        exercise(parser.parse_args().lab.resolve(),Path(folder))
