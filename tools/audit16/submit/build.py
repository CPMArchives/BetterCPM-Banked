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
evidence = HERE.parents[2]/'docs/engineering/evidence'


def digest(data):
    return hashlib.sha256(data).hexdigest()


assert digest(manifest.read_bytes()) == '34f7f52abc8d6cb04675b8efb4494e89003cf99a8e8fcef79b01d938bafd36d1'
expected = {
    'release': json.loads((evidence/'2026-12-30-ccp15-correction/images.json').read_text()),
    'maintenance': {r['profile']+'/'+r['image']: r['sha256'] for r in json.loads(manifest.read_text())}
}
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
    service, sym = asm('session', 0x4c1b)
    assert 0x4c1b+len(service) <= word(0x4c10)
    assert service[sym['BIGMSG']-0x4c1b:] == old[13:50]
    fcb = old.rfind(b'    SYS')-5
    assert old[fcb:fcb+5] in (b'\x01B2HI', b'\x01B2LO') and fcb+36 <= 0x2130
    assert old[0x102:0x10a] == bytes.fromhex('3e01324a00cdb920')
    assert old[0x2b9:0x2c1] == bytes.fromhex('3a4a00b7c8cd5e20')
    assert old[0x2130:0x21bd] == bytes(141)
    setup, labels = asm('install', 0x205e, LENGTH=len(service), WARMOP=warm+35,
                        BIGOP=refused+6, BADOP=refused+11,
                        **{k:sym[k] for k in ('PREP','CANCELQ','BIGMSG','BADMSG')})
    reader, _ = asm('reader', 0x1ff8, DMA=labels['DMA'], STOPQ=sym['STOPQ'])
    put(0x3f30, len(service), service)
    put(0x205e, 48, setup)
    put(0x1e01, 2, labels['INSTALL'].to_bytes(2,'little'))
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
            assert digest(raw) == expected[family][str(key)], key
            data, symbols = link(Path(temp), raw)
            target = out/family/key
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(json.dumps(dict(path=str(target.relative_to(out)), control=digest(raw),
                                  image=digest(data), symbols=symbols)))
