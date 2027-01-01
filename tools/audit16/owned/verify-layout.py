"""Check all changes are confined to the slot and preserve the fixed veneers."""
from pathlib import Path
from hashlib import sha256
import json, sys

if not __debug__:
    raise SystemExit("Assertions required")
controls, images = map(Path,sys.argv[1:])
records = list(map(json.loads,Path('links.jsonl').read_text().splitlines()))
assert len(records)==40
start = 64*512 + 227*128
end = start+8704
for row in records:
    family,rel=row['path'].split('/',1)
    a=(controls/family/'composed'/rel).read_bytes()
    b=(images/row['path']).read_bytes()
    assert sha256(a).hexdigest()==row['control']
    assert sha256(b).hexdigest()==row['image']
    assert a[:start]==b[:start] and a[end:]==b[end:]
    slot=b[start:end]
    assert slot[3:50]==a[start+3:start+50]
    assert slot[:3]==bytes.fromhex('c3a13f')
    assert slot[0x28e:0x293]==bytes.fromhex('0680c34c4c')
    assert slot[0x1f8:0x1ff]==bytes.fromhex('116d4941cd4c4c')
    assert slot[0x2130:0x2132]==slot[0x261:0x263]==bytes.fromhex('18fe')
    assert slot[0x21bd:-2]==a[start+0x21bd:end-2]
print('40 image pairs verified outside and inside BCP1')
