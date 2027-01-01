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
    assert slot[:3]==bytes.fromhex('c3183f')
    assert slot[0x28e:0x293]==bytes.fromhex('0680c34c4c')
    assert slot[0x1f8:0x1ff]==bytes.fromhex('116d4941cd4c4c')
    assert slot[0x2133:0x2135]==slot[0x261:0x263]==bytes.fromhex('18fe')
    cold=int.from_bytes(slot[0x1ffa:0x1ffc],'little')-0x1e00
    assert cold in (0x210f,0x2118)
    assert slot[0x1ff6:0x2118]==a[start+0x1ff6:start+0x2118]
    assert slot[0x1ffc:0x2003]==bytes.fromhex('0618af772310fc')
    assert slot[0x2118:0x2123]==bytes.fromhex('21333f111b4c018600edb0')
    assert slot[0x2133+16:0x2133+18]==bytes.fromhex('205f')
    assert sha256(slot[0x21a4:0x21b9]).hexdigest()=='164a3b2f993db73b962973f174c639f2fda64c58cbdcb1d675cd1a3c42e416fb'
    assert slot[0x21b9:-2]==a[start+0x21b9:end-2]
    assert 0x4c1b+134<=int.from_bytes(b[32640+0x4c10:32640+0x4c12],'little')
print('40 image pairs verified outside and inside BCP1')
