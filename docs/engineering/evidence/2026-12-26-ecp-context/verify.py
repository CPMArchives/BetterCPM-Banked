"""Run in the disposable trial directory after both variants finish."""
import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
for mode, root, size, delta in [('A', Path('.'), 157, 30), ('B', Path('both'), 171, 52)]:
    assert (root/'aware.com').stat().st_size - (root/'stock.com').stat().st_size == delta
    assert (root/'shell/hook.bin').stat().st_size - (base/'shell/hook.bin').stat().st_size == 6
    print(f'{mode}  ctx {size}/192 bytes  SUBMIT +{delta}  hook +6')
    for platform in ['cpmsim', 'romwbw']:
        for k in [62, 63]:
            name = f'{platform}{k}'
            path = f'{platform}-{k}-build/full-map.json'
            old, new = [json.loads((d/path).read_text()) for d in [base, root]]
            assert old['memory'] == new['memory']
            assert old['components']['common'] == new['components']['common']
            assert new['components']['ctx']['size'] == size
            assert (root/(name+'.test')).read_bytes().rstrip().endswith(b'PASS')
            audit = (root/(name+'.audit')).read_bytes()
            assert audit == (base/(name+'.audit')).read_bytes()
            assert audit.count(b'SECOND REFUSED') == 3 and b'SHOULDSTOP' not in audit
            data = (root/(name+'.txt')).read_bytes()
            lines = [s.rstrip(b'\r').split(b'\r')[-1].rstrip() for s in
                     data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n')]
            assert sum(s.strip().endswith(b'PASS 64512 through FCFFh' if k == 63 else b'62 KiB COM passed') for s in lines) == 2
            assert sum(b'VERIFIED 36 POP' in s for s in lines) == 4
            assert b'PASTLIMIT' not in data
            print(name, 'PASS  map/common unchanged  audit identical  maximum programs 2')
            if name == 'cpmsim63':
                print('\n'.join(s.decode('ascii') for s in lines if s))
