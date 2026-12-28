"""Collect a compact record from the six-profile split CCP matrix."""
from ast import literal_eval
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def media(root, m):
    folder = root/('plain' if m.endswith('p') else 'enabled')
    return folder/('Banked-Boot.img' if m.startswith('r') else
                   '62/disks/drivea.dsk' if m == 'cl' else 'disks/drivea.dsk')


def transcript(path):
    lines = path.read_text().splitlines()
    assert lines and lines[-1].startswith('PASS '), path
    entries = []
    for line in lines:
        match = re.fullmatch(r"(.+?) (['\"].*['\"]) [0-9.]+", line)
        if match:
            out = literal_eval(match[2]).replace('\r','').split('A0 [ROOT]>')[0].strip()
            entries.append([match[1],out])
    return entries


def collect(root, lab):
    assert __debug__
    base = json.loads(Path('docs/engineering/evidence/stream-and-bind.json').read_text())
    results = {'tools': {k:digest(lab/k) for k in base['sha256']}}
    assert results['tools'] == base['sha256']
    for mode in ('cp','cm','cl','rp','rm','rl'):
        assert digest(media(root/'rebuilt', mode)) == base[mode]['boot']
        rec = results[mode] = {'base':base[mode]['boot']}
        for build in ('final','life'):
            rec[build] = digest(media(root/build, mode))
        for test in ('bulkfinal','v2','legacyfinal'):
            path = root/test/(mode+'.log')
            transcript(path)
            lines = path.read_text().splitlines()
            rec[test] = {'result':lines[-1], 'log':digest(path)}
            if test != 'legacyfinal':
                assert lines[0] == mode+' '+rec['final' if test=='bulkfinal' else 'life']
                rec[test]['checks'] = [
                    re.findall(r'Q[0-3][0-9]',line) if line.startswith('nest ') else line
                    for line in lines[1:-1]]
            else:
                assert 'Resident RCP' in path.read_text()
                rec[test]['lines'] = len(lines)
        for test in ('mixed','large','small','txn','bounds'):
            path = root/'verified'/test/(mode+'.log')
            calls = transcript(path)
            if test in ('large','small','mixed'):
                assert [v for k,v in calls if k=='b2stat'] == ['+','-']
                assert [v for k,v in calls if k=='seven'] == ['1111111','2222222']
                assert calls[-1] == ['echo %TEST%','BankTwo']
            elif test == 'txn':
                assert ['txn','+'] in calls
            else:
                assert all([cmd,'!'] in calls for cmd in ('retmax','jpmax','bdmax','biomax'))
                assert ['fits','@'] in calls
            rec[test] = {'commands':calls,'result':path.read_text().splitlines()[-1]}
        if mode.startswith('c'):
            rec['roundtrip'] = transcript(root/'round'/(mode+'.log'))
    results['refusal'] = (root/'negative.log').read_text().splitlines()
    assert results['refusal'] == [f'PASS {m} {f}' for m in ('cp','cm','cl')
                                  for f in ('missing O','short R','corrupt C')]
    return results


if __name__ == '__main__':
    print(json.dumps(collect(Path(sys.argv[1]),Path(sys.argv[2])),indent=1))
