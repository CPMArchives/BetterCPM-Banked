"""Verify cold return, queue disposal and order of the resident reload."""
from pathlib import Path
import json,sys
if not __debug__:raise SystemExit('Assertions required')
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
def rows(name):
    path=root/(name+'.jsonl')
    if name=='links' and not path.exists():
        path=root.resolve().parent/'pair'/'links.jsonl'
    return list(map(json.loads,path.read_text().splitlines()))
images={r['path']:r['image'] for r in rows('links')}
assert len(images)==40
cp={name for name in images if 'cpmsim' in name}
rc={name for name in images if name.startswith('maintenance/') and 'romwbw' in name and name.endswith('drivers.img')}
assert len(cp)==16 and len(rc)==4
def verify(group,keys,cycles,queued=False,trace=False):
    records=rows(group)
    assert len(records)==len(keys) and {r['path'] for r in records}==keys
    for r in records:
        assert images[r['path']]==r['image'] and 'error' not in r,r
        assert r['boots']==r['jobs']==cycles+1,r
        if queued:
            assert r['queued'] and not r['queue_left'] and r['queue_on_return']==[False]*cycles,r
        if not trace:continue
        ev=[x.split() for x in r['events']]
        counts=[int(e[1]) for e in ev]
        assert counts==sorted(counts) and max(counts)==cycles+1
        # Filter out addresses executed later as workspace or shell code.
        # Only the immediate sequence from the restored DOCOLD counts.
        starts=[i for i,e in enumerate(ev) if e[0]=='1200' and e[2]=='1']
        assert len(starts)==cycles+1
        for n,i in enumerate(starts):
            boot=ev[i:i+6]
            assert [e[0] for e in boot]==['1200','5800','190f','4c1b','3f33','3df6']
            assert all(e[2:4]==['1','0'] for e in boot[:5])
            assert boot[5][2:]==['0','1','0','255']
            assert int(boot[0][1])==n and all(int(e[1])==n+1 for e in boot[1:])
            if n:
                prior=ev[i-2:i]
                assert [e[0] for e in prior]==['1200','1009']
                marker=['16','239'] if queued else ['0','255']
                assert all(e[2:]==['0','1']+marker for e in prior)
        assert sum(e[0]=='1009' for e in ev)==cycles
        assert all(e[2]=='1' for e in ev if e[0] in ('5800','190f','4c1b'))
        assert all(e[2:]==['0','1','0','255'] for e in ev if e[0]=='1ff8')
    print(group,len(records)*cycles,'public cold returns verified')
verify('ordinary',cp,2)
verify('observed',cp,2,trace=True)
verify('stock-queued',cp,2,True)
verify('queued',cp,2,True,True)
verify('rom',rc,1)
verify('rom-queued',{'maintenance/base/romwbw-63/drivers.img'},1,True)
