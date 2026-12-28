"""Summarize guest observations after the three test groups finish."""
from pathlib import Path
import json, re, sys
root=Path(sys.argv[1])
failure=(root/'negative/cp.log').read_text()
assert 'REPRODUCED shell counter reuse' in failure
data={'negative_cp':re.findall('Q[1-3][0-9]',failure)[-6:]}
assert data['negative_cp']==['Q13','Q23','Q33','Q34','Q24','Q14']
for m in ('cp','cm','cl','rp','rm','rl'):
    def log(group):
        return (root/group/(m+'.log')).read_text()
    v=log('v2')
    stock=log('stock')
    reg=log('legacy')
    assert v.rstrip().endswith('PASS '+m) and stock.rstrip().endswith('PASS stock '+m)
    assert reg.splitlines()[-1].startswith('PASS ')
    assert 'PRIVATE SPAN OK' in stock and 'PUBLIC SAW 4' in v
    chain=[re.findall('Q[1-3][0-9]',s) for s in v.splitlines() if s.startswith('nest ')]
    assert chain==[['Q11','Q21','Q31','Q32','Q22','Q12']]*3
    assert '3?' in v and v.count('SPAN OK')==2
    assert ('62K' if m.endswith('l') else '63K') in v
    rows=[s for s in v.splitlines() if s.startswith(('qtest ','utest '))]
    assert [s.split("'")[1] for s in rows]==['Q01','Q02','Q03','U01','Q04','Q05','3?','Q06','Q07','U02','Q01','Q02','Q01','U03','?','Q01','U01','Q02']
    data[m]=dict(stock_disk_sha256=stock.split()[1],profile_disk_sha256=v.split()[1],
                 route=v.splitlines()[1],stock=[s for s in stock.splitlines() if s.startswith(('big ', 'max62 ', 'qtest ', 'cvcheck '))],
                 profile=rows,nested=chain,public_read='PUBLIC SAW 4',compatibility=reg.splitlines()[-1])
print(json.dumps(data,indent=2))
