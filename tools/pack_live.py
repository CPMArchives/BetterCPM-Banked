"""Pack the 1.0.3 default disk and the launcher's blank work drives."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'BetterCPM-Banked-1.0.3/disks/800/'


def pack(archive):
    digest, name = (ROOT/'docs/releases/BANKED-1.0.3.sha256').read_text().split()
    if sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError('Expected the published ' + name)
    with ZipFile(archive) as kit:
        info = json.loads(kit.read(PREFIX+'inventory.json'))
        disk, = info['disks']
        image = kit.read(PREFIX+'drivea.dsk')
        if (len(image)!=819200 or disk['area']!='A0:' or
                sha256(image).hexdigest()!=disk['sha256'] or len(disk['files'])!=71):
            raise ValueError('Incorrect 800 KiB system disk')
    drives = [image]+[b'\xe5'*((320 if d=='o' else 360)*1024) for d in 'bcdefghijklmnop']
    header = b''.join(len(d).to_bytes(4,'little') for d in drives)
    return gzip.compress(header+b''.join(drives), mtime=0)


if __name__ == '__main__':
    bundle = pack(Path(sys.argv[1]))
    (ROOT/'website/live/banked-1.0.3.bin').write_bytes(bundle)
    raw = gzip.decompress(bundle)
    (ROOT/'website/live/drivea-1.0.3.dsk').write_bytes(raw[64:64+819200])
    print(len(bundle), sha256(raw).hexdigest())
