"""Verify both image families and assemble the warm prefix without a shell."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tools'))
from check_banked_calls import assemble
from check_console_owners import validate

if not __debug__:
    raise SystemExit('Assertions required')
release, maintenance, manifest = map(Path, sys.argv[1:])
evidence = ROOT/'docs/engineering/evidence'
layout = json.loads((evidence/'ccp16-warm/layout.json').read_text())
original = json.loads((evidence/'2026-12-30-ccp15-correction/images.json').read_text())
assert hashlib.sha256(manifest.read_bytes()).hexdigest() == (
    '34f7f52abc8d6cb04675b8efb4494e89003cf99a8e8fcef79b01d938bafd36d1')
corrected = {r['profile']+'/'+r['image']: r['sha256'] for r in json.loads(manifest.read_text())}
original = {k: v for k, v in original.items() if k.endswith('.img')}
assert len(original) == 20 and original.keys() == corrected.keys() and len(layout) == 8
assert all(original[k] != corrected[k] for k in original)


def isolate(work, bank, start, bindings):
    source = ''.join(f'{name} EQU {value}\n' for name, value in bindings.items())
    source += f'        ASEG\n        ORG {start}\n'
    source += (bank/'warm-prefix.inc').read_text() + '        END\n'
    code, symbols = assemble(work, 'z80asm', 'prefix', source, start)
    assert symbols['AGAIN'] == start and len(code) == 23
    return code


def verify(build, expected, work):
    media = build/'composed'
    actual = {str(p.relative_to(media)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in media.rglob('*.img')}
    assert actual == expected, sorted(set(actual.items()) ^ set(expected.items()))
    rows = {}
    for key, sites in layout.items():
        profile = build/'profiles'/key.replace('/', '-out/')
        bank = profile/'tree/src/banked'
        validate(bank)
        meta = json.loads((profile/'new.json').read_text())
        assert meta['rsx']['slots'] == 7 and meta['common'] == 256 + 1024*int(key[-2:])
        assert meta['components'].get('mms-fixed', {}).get('size', 0) <= 512
        disk = (media/key/'drivers.img').read_bytes()[32768:]
        base = meta['components']['console']['offset']
        start = int(sites['again'], 16)
        end = int(sites['settlement'], 16)
        assert disk[base+3:base+6] == b'\xc3'+start.to_bytes(2, 'little')
        prefix = disk[base+start-0x4c00:base+end-0x4c00]
        # Fixed diagnostic labels follow the handoff. FAIL varies by profile.
        links = dict(ENTRYGUARD=meta['entry_guard'], CHECKVIEW=0x1347,
                     FAIL=int.from_bytes(prefix[9:11], 'little'),
                     VIEWBAD=start+63, STACKBAD=start+68)
        assert isolate(work, bank, start, links) == prefix, key
        stack = meta['symbols']['bdos']['UB_STACK']
        raw = isolate(work, ROOT/'src/banked', start, dict(links, UB_STACK=stack))
        assert raw == prefix[:3] + b'\x3a' + stack.to_bytes(2, 'little') + prefix[6:]
        replay = meta['components']['replay']
        assert replay['address'] == 0xf84
        assert disk[replay['offset']:replay['offset']+8] == (
            bytes.fromhex('af 32 ec 18 3a') + stack.to_bytes(2, 'little') + b'\xc9')
        rows[key] = prefix.hex()
    return rows


validate(ROOT/'src/banked')
with tempfile.TemporaryDirectory() as tmp:
    released = verify(release, original, Path(tmp))
    repaired = verify(maintenance, corrected, Path(tmp))
    assert released == repaired
print(json.dumps(dict(release_images=len(original), maintenance_images=len(corrected),
                      maintenance_source='15025239a52890595104f8063cd0a9e5e1f5dda0',
                      staged_prefix_hex=released), sort_keys=True, indent=2))
