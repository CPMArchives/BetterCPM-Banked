"""Recount the saved runs and check the tested layout independently of the console driver."""
from pathlib import Path
from hashlib import sha256
import re
import sys

if not __debug__:
    raise SystemExit('Run with assertions enabled')
root = Path(sys.argv[1])
for target, filename, offset, gate, private, free in (
    ('cp', 'disks/drivea.dsk', 0, 0xfef0, 0x8900, 122240),
    ('r', 'Banked-USB.ide', 1024, 0xfd7f, 0xd600, 244992),
):
    image = (root / filename).read_bytes()
    core = image[offset+0x7f80:offset+0x7f80+0x6e00]
    # Check the assigned stack and linked provider header in the packed core.
    assert core[0x6d2e:0x6d6e] == b'Z'*64
    assert b'\x21\x00\x6f\xcd' in core[0x100:0x140]
    assert core[0x1bf3:0x1bfc] == bytes([0x21, 0, private >> 8, 0x11, 0, 32, 6, 12, 0xc3])
    descriptor = core[0x58e4:0x5900]
    assert descriptor[:8] == bytes.fromhex('0874ec5802000800')
    for pos, key in ((8, b'TCAP'), (18, b'MCON')):
        assert descriptor[pos:pos+6] == key + bytes([127, 0])
        assert 0x58e4 + int.from_bytes(descriptor[pos+6:pos+8], 'little') == gate
    if target == 'cp':
        assert 0x8880 + 128 <= private and private + 1536 <= 0x9000
    else:
        alias = private - 0x8000
        assert 0x4e00 + 7*264 + 3 <= alias and alias + 1536 <= 0x6000 - 512
    print(filename, sha256(image).hexdigest())
    for limits in (False, True):
        name = target + ('-limits' if limits else '') + '.log'
        raw = (root / name).read_bytes()
        text = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', raw)
        count = 1 if limits else 6
        assert text.count(b'PAIRED ANSI') == (2 if limits else 6)
        assert text.count(b'PAIRED VT52') == count
        assert text.count(b'DECLINED') == (2 if limits else 5)
        assert text.count(b'ABSENT') == 2
        assert text.count(('Free bytes %08Xh' % free).encode()) == 2
        assert text.count(b'Basic console') == 2 and b'FAILED' not in text
        if limits:
            assert all(x in text for x in (b'NO LEGACY BINDING', b'RSX rejected', b'03 counter'))
        else:
            assert all(x in text for x in (b'64512 through FCFFh', b'FILE WILL NOT FIT',
                                           b'ASM SDK PASS', b'02 counter', b'Service unavailable'))
        depths = [bytes.fromhex(x.decode()) for x in re.findall(rb'XY([0-9A-F]{4})WPAIRED VT52', text)]
        assert len(depths) == count
        print(name, 'ANSI and VT52 probes', text.count(b'PAIRED ANSI'), count, 'OS/BDOS high water', *map(max, zip(*depths)))
