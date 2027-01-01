"""Read raw link reports captured by maps.py. Count service addresses once."""
import json
from pathlib import Path
import sys

maps=json.loads(Path('docs/engineering/evidence/ccpbank/maps.json').read_text())
result={}
for name,record in maps.items():
    c=json.loads((Path(sys.argv[1])/(record['core_sha256']+'.json')).read_text())['components']
    parts={k:c[k]['size'] for k in ('leaf-engine','ndr-leaf','receiver','ndr','provider','verify','sha256')}
    assert parts['ndr']==512 and parts['leaf-engine']<=2048
    top=0x7400 if name in ('rp','rm') else record['split']
    spans=[
        (0x0100,0x0f80,'RSX input'),
        (0x1000,max(0x1800,0x1000+parts['leaf-engine']+7*264),'engine and directory'),
        (0x2400,0x2700,'leaf and receiver install'),
        (0x2700,0x2840,'NDR stage'),
        (0x2900,0x2b00,'working carrier'),
        (0x3000,0x3200,'NDR'),
        (0x3200,0x4e00,'compact and extended slot alternatives'),
        (0x4e00,0x4e00+7*264+3,'rollback'),
        (0x5e00,0x6000,'alternate NDR'),
        (0x6000,0x6a00,'gateway, verifier, plan and hash install'),
        (0x7300,0x7400,'service stack')]
    if name=='rm':
        spans.append((0x5600,0x5d00,'TCAP alias'))
    cursor=0
    gaps={}
    owners={}
    for start,end,label in sorted(spans+[(top,top,'end')]):
        assert cursor<=start<=end<=top
        if cursor<start:
            gaps[f'{cursor:04X}-{start-1:04X}']=start-cursor
        if end>start:
            owners[f'{start:04X}-{end-1:04X}']=label
        cursor=end
    other=sum(gaps.values())
    result[name]=dict(linked=parts,linked_total=sum(parts.values()),service_span=top,
                      reserved=top-other,unassigned=other,largest=max(gaps.values()),
                      shortfall=8704+8192-other,owners=owners,gaps=gaps)
print(json.dumps(result,indent=2))
