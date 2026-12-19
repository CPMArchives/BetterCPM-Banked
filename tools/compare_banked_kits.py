#!/usr/bin/env python3
"""Compare two extracted kits using independent CP/M 2.2 tests on CCS fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from check_banked_calls import check, ROOT


def qualify(kit, suite, simulator, out):
    source = kit/'source'
    profile = source/'profile'
    images = out/'images'
    # C and D need disposable CCS media. A populated B lacks fixture space.
    subprocess.run([sys.executable,'-B','tools/build_banked_modules.py',profile,
                    '--demo',source/'demo','--media','ccs','--output',
                    images/'basic/ABCDEFGHIJKLMNOP'],cwd=source,check=True,stdout=sys.stderr)
    results = {}
    for key, script, args in [('safe','compat',[profile]),
                              ('scratch','controlled_bios',['--workspace',profile]),
                              ('absent','rc1_compat',['--rc2','--workspace',profile])]:
        output = subprocess.check_output([sys.executable,'-B',ROOT/f'tools/check_banked_{script}.py',
            *args,'--images',images,'--suite',suite,'--simulator',simulator])
        results[key] = json.loads(output)
    return results


def compare(base, candidate):
    for field in ('passed','payload','simulator'):
        check(base['safe'][field]==candidate['safe'][field], field)
    expected = {'0433','0449','0453','0454','0456','0458'}
    for split in ('8000','C000'):
        a,b = (r['safe']['profiles'][split] for r in (base,candidate))
        check(a['count']==b['count']==239, split)
        for name,item in a['programs'].items():
            check(item['binary']==b['programs'][name]['binary'], name)
        for mode in ('scratch','absent'):
            x,y = (r[mode][split] for r in (base,candidate))
            check(x['binary']==y['binary'] and x['cases']==y['cases'], (mode,split))
            status = {k:v.split()[1] for k,v in x['cases'].items()}
            check({k for k,v in status.items() if v=='F'}==expected, status)
            check(status['0450']==('P' if mode=='absent' else '-'),status)
            check(all(v=='P' for k,v in status.items() if k not in expected|{'0450'}),status)


if __name__ == '__main__':
    baseline,kit,suite,sim = (Path(v).resolve() for v in sys.argv[1:])
    with tempfile.TemporaryDirectory() as tmp:
        base, candidate = [qualify(k,suite,sim,Path(tmp)/n)
                           for n,k in [('baseline',baseline),('candidate',kit)]]
        compare(base,candidate)
        print(json.dumps(dict(baseline=base,candidate=candidate),indent=2,sort_keys=True))
