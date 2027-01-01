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
    assert slot[:3]==bytes.fromhex('c3333f')
    assert slot[0x28e:0x293]==bytes.fromhex('0680c34a4c')
    assert slot[0x1f8:0x1ff]==bytes.fromhex('116d4941cd4a4c')
    assert slot[0x2ca:0x2cd]==bytes.fromhex('cd3958')
    assert slot[0x38d:0x38f]==bytes.fromhex('18fe')
    assert slot[0x38d+124:0x38d+126]==bytes.fromhex('18fe')
    assert slot[0x38d+232:0x38d+235]==bytes.fromhex('c31b4c')
    assert slot[0x38d+318:0x58d]==bytes(194)
    assert slot[0x2133:0x213e]==bytes.fromhex('218d21111b4c017c00edb0')
    assert slot[0x21bd:-2]==a[start+0x21bd:end-2]
    bank=b[32640:]
    assert 0x4c1b+124<=int.from_bytes(bank[0x4c10:0x4c12],'little')
    assert 0x190f+108<=int.from_bytes(bank[0x1904:0x1906],'little')
    assert 0x5800+86<=row['symbols']['MIRROR']==0x5860
    # Simulate the installer's absolute stores and block copies up to cold B2.
    m=bytearray(bank[:65536])
    m[0x1e00:0x4000]=slot
    pc=0x3f33
    for step in range(64):
        op=m[pc];pc+=1
        word=int.from_bytes(m[pc:pc+2],'little')
        if op==0xc3:
            assert word==0x3df6
            break
        if op in (1,17,33,34,50):
            if op==1:bc=word
            if op==17:de=word
            if op==33:hl=word
            if op==34:m[word:word+2]=hl.to_bytes(2,'little')
            if op==50:m[word]=acc
            pc+=2
        elif op in (0x0e,0x36,0x3e):
            if op==14:bc=(bc&0xff00)|m[pc]
            if op==54:m[hl]=m[pc]
            if op==62:acc=m[pc]
            pc+=1
        else:
            assert op==0xed and m[pc]==0xb0 and 0<bc<512
            for _ in range(bc):
                m[de]=m[hl];hl+=1;de+=1
            bc=0;pc+=1
    else: raise AssertionError('installer did not transfer')
    assert m[0x218d:0x238d]==bytes(512) and m[0x5860]==255
    assert m[0x4c1b:0x4c97]+m[0x190f:0x197b]+m[0x5800:0x5856]==slot[0x38d:0x38d+318]
    assert m[0x5861:0x5900]==bank[0x5861:0x5900]
    sym=row['symbols']
    warm=int.from_bytes(m[0x4c04:0x4c06],'little')
    for addr,name in [(0x4866,'RESETQ'),(0x4875,'LOW'),(sym['NOTICE'],'LOW'),
                      (warm+23,'GUARD'),(warm+34,'CANCELQ')]:
        assert m[addr:addr+3]==bytes([205])+sym[name].to_bytes(2,'little')
print('40 controls, slots, resident copies and hooks verified')
