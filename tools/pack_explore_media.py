"""Pack the Banked 1.5 browser disks from tools/ccp15/build.sh's composed directory."""
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'packaging/banked-1.5'))
from pack import sha, stamp

live = root/'website/live'
qualified = json.loads((root/'docs/engineering/evidence/2026-12-30-ccp15-correction/images.json').read_text())
composed = Path(sys.argv[1]).resolve()
profiles = {'62':'base/cpmsim-62', '63':'plain/cpmsim-63',
            'mms':'tc/cpmsim-63', 'rom':'plain/romwbw-63'}
with TemporaryDirectory() as tmp:
    for profile, directory in profiles.items():
        name = directory+'/complete.img'
        image = composed/name
        if sha(image.read_bytes()) != qualified[name]:
            raise ValueError('Unqualified image: '+name)
        output = Path(tmp)/profile
        stamp(image, output)
        data = output.read_bytes()
        if sha(data) not in (live/'console.js').read_text():
            raise ValueError('Console does not recognize '+profile)
        print(profile, sha(data))
        (live/f'banked-1.5-{profile}.bin').write_bytes(gzip.compress(data, mtime=0))
        (live/f'banked-1.5-{profile}.raw').write_bytes(data.rstrip(b'\xe5'))
