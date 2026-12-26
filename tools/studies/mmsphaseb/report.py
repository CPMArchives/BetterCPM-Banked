"""Check paired guest evidence from the study directory."""
from pathlib import Path
import hashlib, os, re, sys

assert __debug__
prefix = sys.argv[1]
for v in ('cp', 'rc'):
    tag = 'boot-study-' + v + '63'
    d = Path(f'integrate-{prefix}{v}-{v}-single-fit') / v
    host = (Path(os.environ['SAFE']) / prefix / v).read_text()
    guest = (d / (tag + '.log')).read_bytes()
    assert 'PASS ABI ' + tag in host and 'Traceback' not in host
    assert 'size 512\n' in host if v == 'cp' else 'with pre-save and scratch 506\n' in host
    assert guest.count(b'PHASE PASS') == 3 and b'PHASE FAIL' not in guest
    assert guest.count(b'PASS 64512 through FCFFh') == 2
    assert b'MMS unavailable' in guest and b'NO SLOT' in guest
    assert b'MMS PASS' in guest and b'01 counter' in guest
    tail = int(re.search(r'linked minimum (\d+)',host)[1])
    pinned = (57 + (tail + 127)//128)*128
    expected = f'Free bytes {8388608-8192-pinned:08X}h'
    assert expected.encode() in guest
    for line in host.splitlines():
        if line.startswith(('boot-study-', 'size ', 'with pre-save', 'XSUB ', 'end before', 'irq banked', 'linked minimum', 'pinned ', 'bank ', 'PASS ABI')):
            print(line)
    for name in ('free.bin','phase.bin','resident.mac',tag+'.log'):
        data = (d/name).read_bytes()
        print(name, len(data), hashlib.sha256(data).hexdigest())
    for line in guest.splitlines():
        if line.startswith((b'NO SLOT',b'MMS ',b'Free bytes ',b'PHASE ',b'PASS 64512',b'RSX updated',b'01 counter')):
            print(line.decode('ascii').strip())
    print()
