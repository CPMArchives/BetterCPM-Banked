"""Pack all three verified cpmsim factory images for Try It Live."""
from hashlib import sha256
from pathlib import Path
from banked_version import VERSION
import gzip
import sys
from zipfile import ZipFile

LIVE = Path(__file__).resolve().parents[1]/'website/live'
archive = Path(sys.argv[1])
with ZipFile(archive) as kit:
    for profile in ('63', '62', 'mms'):
        disk = kit.read(f'{archive.stem}/factory/{profile}/drivea.dsk')
        digest = sha256(disk).hexdigest()
        if len(disk) != 8519680 or f"{profile}:'{digest}'" not in (LIVE/'console.js').read_text():
            raise ValueError(f'Unexpected {profile} KiB image: {digest}')
        stem = LIVE/f'banked-{VERSION}-{profile}'
        # Older browsers can restore the E5 padding without a gzip decoder.
        Path(str(stem)+'.raw').write_bytes(disk.rstrip(b'\xe5'))
        Path(str(stem)+'.bin').write_bytes(gzip.compress(disk, mtime=0))
        print(profile, digest)
