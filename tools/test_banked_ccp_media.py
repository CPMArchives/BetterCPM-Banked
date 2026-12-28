"""Audit a clean build_banked_13 output and exercise public CLI refusal paths."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import banked_ccp_media as media
import build_banked_commands as commands
from check_banked_calls import check


def refuse(work, disk, package):
    source, image, output = work/'disk', work/'ccp', work/'out'
    source.write_bytes(disk)
    image.write_bytes(package)
    result = subprocess.run([sys.executable, '-B', media.ROOT/'tools/build_banked_commands.py',
                             'install', source, image, output], capture_output=True)
    check(result.returncode and b'ValueError' in result.stderr and not output.exists()
          and source.read_bytes() == disk, 'expected refusal with input intact and no output')


def audit(root):
    files = [root/'enabled/62/disks/drivea.dsk']
    files.extend(root/profile/name for profile in ('enabled', 'plain')
                 for name in ('disks/drivea.dsk', 'Banked-Boot.img'))
    catalog = {}
    for path in files:
        disk = path.read_bytes()
        package = media.extract(disk)
        dual = path.suffix == '.img'
        mini = media.mini(dual) * (2 if dual else 1)
        catalog[media.identity(disk)] = [sha256(x).hexdigest() for x in (package, mini)]
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            refuse(work, disk, mini[:-1])
            refuse(work, disk, mini[:-1]+bytes([mini[-1]^1]))
            # Recompute the CRC to isolate the entry check.
            invalid = commands.package(bytes(3)+mini[3:media.SLOT-2])
            refuse(work, disk, invalid+mini[media.SLOT:])
            refuse(work, disk[:0x8080]+bytes(1088)+disk[0x84c0:], mini)
            if dual:
                refuse(work, disk, mini[:media.SLOT])
                refuse(work, disk, mini[:media.SLOT]+package[media.SLOT:])
                refuse(work, disk[:0x6000]+bytes(1024)+disk[0x6400:], mini)
                damaged = bytearray(disk)
                damaged[239*512] ^= 1
                check(commands.install(damaged, package) == disk, 'manual tail repair')
            print(path.name, 'passed')
    return catalog


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('images', type=Path)
    args = parser.parse_args()
    result = audit(args.images)
    print(json.dumps(result, indent=2, sort_keys=True))
    check(result == json.loads((media.ROOT/'tools/banked_ccp_media.json').read_text()),
          'review changed core and package identities before requalification')
