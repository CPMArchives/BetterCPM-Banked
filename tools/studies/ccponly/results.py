"""Collect abbreviated guest output. Arguments: BUILD LAB LOGS."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import re
import sys

build,lab,logs=map(Path,sys.argv[1:])
assert __debug__

def digest(file):
    return sha256(file.read_bytes()).hexdigest()

def commands(path):
    lines=path.read_text().splitlines()
    assert lines[-1].startswith('PASS '),path
    for line in lines:
        m=re.fullmatch(r"(.+?) (['\"].*['\"]) [0-9.]+",line)
        if m:
            output=ast.literal_eval(m[2]).replace('\r','').split('A0 [ROOT]>')[0].strip()
            yield [m[1],output]
        else:
            yield line

data={'sha256':{p:digest(lab/p) for p in ('Banked-linear/cpmsim','RC2014/rc2014-usb','RC2014/RCZ80_std.rom')}}
for mode in ('cp','cm','cl','rp','rm','rl'):
    folder=build/('plain' if mode.endswith('p') else 'enabled')
    image=folder/('Banked-Boot.img' if mode.startswith('r') else
                  '62/disks/drivea.dsk' if mode=='cl' else 'disks/drivea.dsk')
    row=data[mode]={'boot':digest(image)}
    for suite in ('mixed','txn','large','small','bounds','regress'):
        row[suite]=list(commands(logs/suite/(mode+'.log')))
    checks=[x[1] for x in row['mixed'] if x[0]=='check']
    assert checks==['=']*5
    for cmd in ('bind','again'):
        assert [cmd,'+'] in row['mixed']
    assert ['txn','+'] in row['txn']
    for suite in ('mixed','large','small'):
        assert [x[1] for x in row[suite] if x[0]=='seven']==['1111111','2222222']
print(json.dumps(data,indent=1))
