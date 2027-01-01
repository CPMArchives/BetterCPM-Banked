"""Pack the four Banked browser disks from a qualified composed directory."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
from banked_version import VERSION
import sys

root = Path(__file__).resolve().parents[1]
live = root/'website/live'
catalog = root/f'packaging/banked-{VERSION}/qualified-images.json'
qualified = {row['profile']: row['sha256'] for row in json.loads(catalog.read_text())
             if row['image'] == 'complete.img'}
composed = Path(sys.argv[1]).resolve()
profiles = {'62':'base/cpmsim-62', '63':'plain/cpmsim-63',
            'mms':'tc/cpmsim-63', 'rom':'plain/romwbw-63'}
console = (live/'console.js').read_text()
for profile, directory in profiles.items():
    # These images already carry the release version. Preserve the exact bytes.
    data = (composed/directory/'complete.img').read_bytes()
    digest = sha256(data).hexdigest()
    if len(data) != 8519680 or digest != qualified[directory]:
        raise ValueError('Unqualified image: '+directory)
    if f"{profile}:'{digest}'" not in console:
        raise ValueError('Console does not recognize '+profile)
    print(profile, digest)
    (live/f'banked-{VERSION}-{profile}.bin').write_bytes(gzip.compress(data, mtime=0))
    (live/f'banked-{VERSION}-{profile}.raw').write_bytes(data.rstrip(b'\xe5'))
