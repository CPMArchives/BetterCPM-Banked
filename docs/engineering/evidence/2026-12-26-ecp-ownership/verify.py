from bound import check
check()
from pathlib import Path
import json
import sys

base = Path(sys.argv[1])
for mode, size in [('explicit', 179), ('auto', 189)]:
    root = Path(mode)
    assert (root/'shell/hook.bin').stat().st_size == 218
    for platform in ['cpmsim', 'romwbw']:
        key = platform+'63'
        path = platform+'-63-build/full-map.json'
        old, new = [json.loads((p/path).read_text()) for p in [base, root]]
        assert old['memory'] == new['memory']
        assert old['components']['common'] == new['components']['common']
        assert new['components']['ctx']['size'] == size
        assert (root/(key+'.test')).read_bytes().rstrip().endswith(b'PASS')
        audit = (root/(key+'.audit')).read_bytes()
        assert audit == (base/(key+'.audit')).read_bytes()
        assert b'SHOULDSTOP' not in audit and audit.count(b'SECOND REFUSED') == 3
        data = (root/(key+'.txt')).read_bytes()
        lines = [s.rstrip(b'\r').split(b'\r')[-1].rstrip() for s in
                 data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n')]
        console = b'\n'.join(s for s in lines if s)
        assert console.count(b'PASS 64512 through FCFFh') == 2
        assert console.count(b'VERIFIED 36 POP') == 4
        assert console.count(b'43RESOLVER>ping') == 5
        assert b'PASTLIMIT' not in data and b'ECHO OLD' not in data
        assert (b'LEGACYEND' in console) == (mode == 'explicit')
        collision = console.split(b'> submit r1\n')[1].split(b'> ping\n')[0]
        assert (b'D2RESOLVER>PING' in collision) == (mode == 'auto')
        print(mode, key, 'PASS  ctx', size, 'hook 218  map/common unchanged  audit identical')
        print(console.decode('ascii', errors='backslashreplace'))
