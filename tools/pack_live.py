"""Build the browser media from the published, immutable Banked 1.0.1 kit."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
PROFILE = 'basic/abi2/8000'
PREFIX = 'BetterCPM-Banked-1.0.1/'


def pack(archive):
    digest, name = (ROOT/'docs/releases/BANKED-1.0.1.sha256').read_text().split()
    if sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError('Expected the published ' + name)
    data = bytearray()
    sizes = []
    with ZipFile(archive) as kit:
        manifest = json.loads(kit.read(PREFIX+'manifests/'+PROFILE+'.json'))
        for drive in 'abcdefghijklmnop':
            filename = 'drive'+drive+'.dsk'
            image = kit.read(PREFIX+'factory/'+PROFILE+'/'+filename)
            if sha256(image).hexdigest() != manifest[filename]:
                raise ValueError(filename)
            sizes.append(len(image))
            data.extend(image)
    # A short length table preserves unequal C/D/O geometries and the shared P/A unit.
    return gzip.compress(b''.join(n.to_bytes(4, 'little') for n in sizes)+data, mtime=0)


if __name__ == '__main__':
    bundle = pack(Path(sys.argv[1]))
    (ROOT/'website/live/banked-1.0.1.bin').write_bytes(bundle)
    print(len(bundle), sha256(gzip.decompress(bundle)).hexdigest())
