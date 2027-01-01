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
    service, sym = asm('session',0x4c1b,PREP=0x1911,FINISH=0x192b)
    extra, e = asm('extra',0x190f,CHECK=sym['CHECK'])
    assert (len(service),len(extra),e['PREP'],e['FINISH'])==(134,41,0x1911,0x192b)
    assert 0x4c1b+len(service)<=word(0x4c10)
    # First stage borrows only the cold FCB's zeroed extent fields
    # and the existing seed area. B2 clears those fields before OPEN.
    start=int.from_bytes(old[0x1ffa:0x1ffc],'little')
    assert start in (0x3f0f,0x3f18)
    assert old[0x1ff6:0x1ffa]==bytes.fromhex('31b07021')
    assert old[0x1ffc:0x2003]==bytes.fromhex('0618af772310fc')
    assert old[start-0x1e0c:start-0x1e00] in (b'\x01B2HI    SYS',b'\x01B2LO    SYS')
    assert old[0x2118:0x21bd]==bytes(165)
    assert sym['REPAIR']==0x4c8c and sym['COMMIT']==0x4c9b
    assert bank[0x6335:0x6343]==bytes.fromhex('7bfeff2805e61f32ef6c3aef6cc9')
    assert old[0x28e:0x2b9]==bytes.fromhex(
        'c5d51eff0e20cd050032b8201e000e20cd0500d1c1cd0500f5c5d5e53ab8205f0e20cd0500e1d1c1f1c900')
    assert old[13:50]==b'\r\nFILE WILL NOT FIT\r\n$\r\nREAD ERROR\r\n$'
    setup,_=asm('install',0x3f18)
    patch,_=asm('patch',0x2093,GATE=warm+23,WARMOP=warm+35,
                BIGOP=refused+6,BADOP=refused+11,GUARD=sym['GUARD'],CANCELQ=sym['CANCELQ'])
    reader,_=asm('reader',0x1ff8,OWN=sym['OWN'])
    put(0x3f33,134,service)
    put(0x3f18,27,setup)
    put(0x205e,3,bytes.fromhex('c31119'))
    put(0x2061,45,extra)
    put(0x208e,5,bytes.fromhex('0680c3')+sym['OWN'].to_bytes(2,'little'))
    put(0x2093,38,patch)
    put(0x1e01,2,bytes.fromhex('183f'))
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
