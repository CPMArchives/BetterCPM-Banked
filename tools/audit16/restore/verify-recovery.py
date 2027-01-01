"""Validate the cross product against the uninterrupted guest traces."""
import json, sys
from pathlib import Path
if not __debug__:
    raise SystemExit('Assertions required')
root = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
rows=list(map(json.loads,(root/'results.jsonl').read_text().splitlines()))
paths={r['tail']:[e.split()[0] for e in r['events'] if e.split()[4]=='199']
       for r in rows if r['point']=='ffff'}
assert len(paths[True])==65 and len(paths[False])==62
expected=set()
for tail in (True,False):
    def add(p,v='4c03',owner=7,variant=1,second='0'):
        expected.add((tail,p,v,owner,variant,second))
    add('ffff')
    for v in ('4c03','4c0f'):
        for p in paths[tail]:
            add(p,v)
    for p in ('633c','633f'):
        for owner in (0,1,31):
            add(p,owner=owner)
    for variant in (2,3,4,5,6):
        add('633c',variant=variant)
    for s in '4c8c 4c8e 4c90 4c93 4c94 4c96 4c97 4c99 4c9b 4c9e'.split():
        add('633c',second=s)
assert len(expected)==298
writes=skips=0
for r in rows:
    key=tuple(r[k] for k in ('tail','point','vector','owner','variant','second'))
    expected.remove(key)
    tail,p,v,u,mode,s=key
    events=[e.split() for e in r['events']]
    pcs=[e[0] for e in events]
    op=16 if tail else 19
    assert r['queue']==tail and int(events[0][1])==op and int(events[0][3])==u,key
    calls=[int(e[1]) for e in events if e[0]=='6000']
    assert calls in ([32,op],[32,op,32]),key
    if p=='ffff':
        assert r['end']==f'1fff 7 {op} 0 0'
        continue
    index,=[i for i,e in enumerate(events) if e[5]=='1']
    assert pcs[index]==p and int(events[index][4])==192+u
    assert [e[0] for e in events if e[5]=='2']==([] if s=='0' else [s])
    assert pcs.count('4c1d')==1+(s!='0')+(mode==6)
    assert '6000' not in pcs[index+1:] and '1e03' not in pcs and '1fff' not in pcs
    assert pcs[-1]=='4c1b'
    live=int(events[index][3])
    tag=192+u
    if mode==2: live=5
    if mode==3: tag=231
    if mode==5: tag=198
    repair=bool(mode and tag<224 and not live and tag!=192)
    want=(tag & 31) if repair else live
    assert r['end']==f'4c1b {want} {tag} 1 {int(s!="0")}',key
    assert sum(e[0]=='4c9b' and e[5]=='0' for e in events)==int(repair)
    if mode==1:
        assert int(r['end'].split()[1]) == u,key
    if mode==1 and u==7 and s=='0':
        assert want==7
        assert live==(0 if paths[tail].index(p)<=paths[tail].index('633c') else 7)
        writes+=int(repair)
        skips+=int(not repair)
assert not expected
print(len(rows),'boots verified.',writes,'repairs and',skips,'skips across both warm vectors.')
