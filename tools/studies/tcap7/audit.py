"""Recount the saved runs and check the tested layout independently of the console driver."""
from pathlib import Path
from hashlib import sha256
from binascii import crc_hqx
import re
import sys

if not __debug__:
    raise SystemExit('Run with assertions enabled')
root = Path(sys.argv[1])
tree = Path(sys.argv[2])
for target, filename, offset, private, free in (
    ('cp', 'disks/drivea.dsk', 0, 0x8900, 122240),
    ('r', 'Banked-USB.ide', 1024, 0xd600, 244992),
):
    image = (root / filename).read_bytes()
    core = image[offset+0x7f80:offset+0x7f80+0x6e00]
    # Check the assigned stack and linked provider header in the packed core.
    assert core[0x6d2e:0x6d6e] == b'Z'*64
    assert b'\x21\x00\x6f\xcd' in core[0x100:0x140]
    assert core[0x58c0:0x58c8] == bytes([0x21, 0, private >> 8, 0x11, 0, 32, 6, 14])
    assert core[0x2d06:0x2d09] == bytes.fromhex('c36b6e')
    # The cold entry alone initializes the transient span. Link the
    # candidate's page guard to this profile's actual GET, PUT and WINDOW.
    launch = core[0x1900:0x1b00]
    clear = bytes.fromhex('214000114000011800cd')
    assert launch.count(clear) == 1 and launch.index(clear) == 67
    assert (private+1568).to_bytes(2, 'little') not in launch
    gates = 'c38b40c38e404fff' if target=='cp' else 'c3ab40c3ae4022fc'
    assert core[0x1bad:0x1bb5] == bytes.fromhex(gates)
    assert core[0x2da7:0x2daa] == bytes([205])+(private+1644).to_bytes(2,'little')
    for protocol, flags in (('ansi', 15), ('vt52', 7)):
        blob = (tree / (('rc' if target=='r' else 'cp') + protocol + '.dat')).read_bytes()
        assert len(blob) == 1792
        crc_at = 0x2d66 if protocol == 'ansi' else 0x2d6d
        assert core[crc_at:crc_at+2] == crc_hqx(blob,65535).to_bytes(2,'little')
        assert blob[1644:1657] == bytes.fromhex('2140000e18cdad1bb7c02ab31b')
        assert blob[1568:1584] == bytes.fromhex('6f610ef7c30500006f610ef8c3050000')
        assert blob[1584:1592] == b'TC'+bytes([2,8,24,80,flags,2 if flags==15 else 0])
        descriptor = blob[1600:1628]
        base = private + 1600
        assert descriptor[:2] == b'\x08t'
        assert int.from_bytes(descriptor[2:4], 'little') == base+8
        for pos, key, version, gate in ((8,b'TCAP',2,64),(18,b'MCON',1,72)):
            assert descriptor[pos:pos+6] == key+bytes([version,0])
            assert (base+int.from_bytes(descriptor[pos+6:pos+8],'little')) & 65535 == gate
        assert descriptor[-2:] == bytes([2 if target=='cp' else 32,0])
    if target == 'cp':
        assert 0x8880 + 128 <= private and private + 1792 <= 0x9000
    else:
        alias = private - 0x8000
        assert 0x4e00 + 7*264 + 3 <= alias and alias + 1792 <= 0x6000 - 512
    print(filename, sha256(image).hexdigest())
    for mode in ('switch', 'limits', 'coexist'):
        limits = mode == 'limits'
        coexist = mode == 'coexist'
        name = target + ('-'+mode if mode!='switch' else '') + '.log'
        raw = (root / name).read_bytes()
        text = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', raw)
        count = 6 if mode == 'switch' else 1
        assert text.count(b'PAIRED ANSI') == (2 if limits else 3 if coexist else 6)
        assert text.count(b'PAIRED VT52') == count
        assert text.count(b'DECLINED') == (2 if limits or coexist else 5)
        assert text.count(b'ABSENT') == (3 if limits or coexist else 2)
        assert text.count(('Free bytes %08Xh' % free).encode()) == 2
        assert text.count(b'Basic console') == 2 and b'FAILED' not in text
        if coexist:
            assert all(x in text for x in (b'TEN SERVICES', b'FOREIGN SET', b'FOREIGN PRESERVED'))
            assert all(x in text for x in (b'TCAP 2.0', b'MCON 1.0', b'NDR  ', b'01 counter', b'02 counter',
                                           b'Maximum loadable COM: 64512 bytes', b'Managed bytes'))
            assert all(('ZZZ'+i+' 1.0').encode() in text for i in 'ABCDEFG')
            assert text.count(('Free bytes %d' % free).encode()) >= 2
        elif limits:
            assert all(x in text for x in (b'DIRECT ABI OPEN', b'RSX rejected', b'03 counter'))
            assert text.count(b'GUARD PASS') == 2 and text.count(b'RSX rejected') == 3
            assert all(x in text for x in (b'01 counter', b'02 counter', b'RSX updated'))
        else:
            assert all(x in text for x in (b'64512 through FCFFh', b'FILE WILL NOT FIT',
                                           b'ASM SDK PASS', b'02 counter', b'Service unavailable'))
        depths = [bytes.fromhex(x.decode()) for x in re.findall(rb'XY([0-9A-F]{4})WPAIRED VT52', text)]
        assert len(depths) == count
        print(name, 'ANSI and VT52 probes', text.count(b'PAIRED ANSI'), count, 'OS/BDOS high water', *map(max, zip(*depths)))
