"""PYTHONPATH=tools python3 -B tools/studies/ccponly/evidence.py RUNS LAB"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

import banked_ccp_media as media

runs, lab = map(Path,sys.argv[1:])
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def transcript(f):
    lines = f.read_text().splitlines()
    assert lines[-1].startswith('PASS'), f
    out = []
    for line in lines:
        match = re.fullmatch(r"(.+?) (['\"].*['\"])(?: [0-9.]+)?",line)
        if match:
            guest = ast.literal_eval(match[2]).replace('\r','').split('A0 [ROOT]>')[0].strip()
            if match[1]=='nest':
                guest=' '.join(re.findall(r'Q[0-3][0-9]',ast.literal_eval(match[2])))
            out.append([match[1],guest])
        elif '  ' not in line or '/' not in line:
            out.append(line)
    return out

assert __debug__
report = {'sha256':{s:digest(lab/s) for s in ('Banked-linear/cpmsim','RC2014/rc2014-usb','RC2014/RCZ80_std.rom')}}
for m in ('cp','cm','cl','rp','rm','rl'):
    path = Path('plain' if m.endswith('p') else 'enabled') / ('Banked-Boot.img' if m.startswith('r') else '62/disks/drivea.dsk' if m=='cl' else 'disks/drivea.dsk')
    disk = (runs/'b2'/path).read_bytes()
    assert disk == (runs/'b1'/path).read_bytes()
    row = report[m] = {'repack':hashlib.sha256(disk).hexdigest()}
    try:
        media.replace(disk,media.extract(disk),lambda _:None)
    except ValueError as error:
        assert str(error)=='unknown or damaged system'
        row['offline']=str(error)
    else:
        raise AssertionError('expected catalog refusal')
    for test in ('small','large','mixed','guard','local','bounds','provider','v2'):
        row[test]=transcript(runs/test/(m+'.log'))
    row['control']=transcript(runs/'control'/m)
    if m in ('cp','cm'):
        row['separate']=digest(runs/'high'/path)
        row['safe']=transcript(runs/'safe'/(m+'.log'))
print(json.dumps(report,indent=1))
