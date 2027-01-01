"""Link the experimental default package into disposable control copies."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from banked_ccp_media import START, SLOT
from build_banked_commands import package, validate
from check_banked_calls import assemble

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit('Assertions required')
controls, manifest, out = map(Path, sys.argv[1:])

def digest(data):
    return hashlib.sha256(data).hexdigest()

expected = {r['path']:r['control'] for r in map(json.loads,manifest.read_text().splitlines())}
assert len(expected)==40
out.mkdir()
def link(work, image):
    bank = image[32640:]
    old = image[START:START+SLOT]
    validate(old)
    slot = bytearray(old)

    def put(addr, size, code):
        at = addr-0x1e00
        assert len(code) <= size and 0 <= at <= SLOT-size-2
        slot[at:at+size] = code.ljust(size, b'\0')

    def word(addr):
        return int.from_bytes(bank[addr:addr+2], 'little')

    def asm(name, origin, **links):
        src = ''.join(f'{k} EQU {v}\n' for k, v in links.items())
        return assemble(work, 'z80asm', name, src+(HERE/(name+'.mac')).read_text(), origin)

    warm, refused = word(0x4c04), word(0x4c16)
    assert bank[warm+34:warm+37] == bytes.fromhex('cd061e')
    assert word(refused+6) == 0x1e0d and word(refused+11) == 0x1e23
    assert bank[0x5d7:0x5e8] == bytes.fromhex('32fb48e1f1c9')+b'$$$     SUB'
    assert old[:3] == bytes.fromhex('c3f63d') and old[0x1f8:0x20e] == bytes.fromhex(
        '116d49cd8e203c28b71180000e1acd05003e01324a00')
    assert word(0x1901)==0x190f and word(0x1904)>=0x195d
    assert bank[warm+23:warm+26]==bytes.fromhex('3a9518')
    assert word(0x1904) in (0x197b,0x1984)
    assert bank[0x5800:0x5804]==bytes.fromhex('af000011')
    assert bank[0x585a:0x5861]==bytes.fromhex('42434249010102')
    assert bank[0x6335:0x6343]==bytes.fromhex('7bfeff2805e61f32ef6c3aef6cc9')
    assert bank[0x4865:0x4869]==bytes.fromhex('af324a00')
    assert bank[0x4875:0x4878]==bytes.fromhex('3a4a00')
    notice=bank.index(bytes.fromhex('3a4a00b7c8219518'),0x300,0x350)
    assert old[0x38d:0x58d]==bytes(512) and old[0x2133:0x21bd]==bytes(138)
    assert old[0x2ca:0x2cd]==bytes.fromhex('324a00')
    pair, ps = asm('pair',0x5800)
    extra, es = asm('extra',0x190f,**{k:ps[k] for k in ('GETC','ZEROQ','STOPQ')})
    service, ss = asm('session',0x4c1b,**{k:ps[k] for k in
        ('READQ','LOW','RESETQ','WRITEQ','GETB','GETC')},
        **{k:es[k] for k in ('DONE','PREP','RAW','REPAIR')})
    sym={**ps,**es,**ss}
    assert len(pair)<=96 and len(extra)<=108 and len(service)<=word(0x4c10)-0x4c1b
    assert extra[es['BIGMSG']-0x190f:][:37]==old[13:50]
    setup,_=asm('install',0x3f33,GATE=warm+23,WARMOP=warm+35,
                BIGOP=refused+6,BADOP=refused+11,NOTICE=notice,
                SIZEQ=len(service),SIZEX=len(extra),SIZEP=len(pair),
                **{k:sym[k] for k in ('GUARD','CANCELQ','BIGMSG','BADMSG','RESETQ','LOW')})
    reader,_=asm('reader',0x1ff8,OWN=sym['OWN'])
    put(0x218d,512,service+extra+pair)
    put(0x3f33,138,setup)
    put(0x205e,3,bytes.fromhex('c31119'))
    put(0x208e,43,bytes.fromhex('0680c3')+sym['OWN'].to_bytes(2,'little'))
    put(0x20ca,3,bytes([205])+sym['RESETQ'].to_bytes(2,'little'))
    put(0x1e01,2,bytes.fromhex('333f'))
    sym.update(SIZEQ=len(service),SIZEX=len(extra),SIZEP=len(pair),NOTICE=notice)
    put(0x1ff8, 22, reader)
    target = sym['CANCELQ'].to_bytes(2,'little')
    put(0x203f, 12, b'\xcd'+target)
    put(0x20b9, 5, b'\xc3'+target)
    put(0x1f02, 8, bytes.fromhex('cdbe20'))  # old cold-only cleanup
    new = package(bytes(slot[:-2]))
    validate(new)
    return image[:START]+new+image[START+SLOT:], sym


with tempfile.TemporaryDirectory() as temp:
    for family in ('maintenance','release'):
        root = controls/family/'composed'
        paths = sorted(root.rglob('*.img'))
        assert len(paths) == 20
        for path in paths:
            key = path.relative_to(root)
            raw = path.read_bytes()
            assert digest(raw) == expected[family+'/'+str(key)], key
            data, symbols = link(Path(temp), raw)
            target = out/family/key
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(json.dumps(dict(path=str(target.relative_to(out)), control=digest(raw),
                                  image=digest(data), symbols=symbols)))
