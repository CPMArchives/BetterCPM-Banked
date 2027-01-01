"""Replay the coverage and guest invariants independently of a simulator."""
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit('Assertions required')
root = Path(sys.argv[1])


def rows(file):
    return [json.loads(line) for line in (root/(file+'.jsonl')).read_text().splitlines()]


links = rows('links')
images = {r['path']:r['image'] for r in links}
assert len(images) == len(links) == 40
assert all(len(r['image']) == 64 and r['control'] != r['image'] for r in links)
for row in links:
    notice=0x32d if '/cpmsim-63/' in row['path'] else 0x32e
    assert row['symbols']==dict(links[0]['symbols'],NOTICE=notice)
for family in ('release', 'maintenance'):
    assert sum(k.startswith(family+'/') for k in images) == 20


def verify(records, keys):
    assert len(records) == len(keys)
    assert {(r['profile'], r['case']) for r in records} == keys
    for r in records:
        assert r['image'] == images['maintenance/'+r['profile']+'/drivers.img']


normal = {'direct','tail','last','signalled','successor'}
profiles = {'base/cpmsim-63','base/cpmsim-62','tc/cpmsim-63','plain/cpmsim-63','base/romwbw-63'}
stock = rows('ordinary') + rows('romwbw')
verify(stock, {(p,c) for p in profiles for c in normal})
assert all(r['stock'] and r['resumed'] for r in stock)

observed = rows('cancellation')
faults = {'before','after','failed','repeat'}
producer = {'close_error','delete_error'}
verify(observed, {('base/cpmsim-63',c) for c in normal|faults|producer|{'absent','read'}})
for r in observed:
    c = r['case']
    op = 0 if c=='direct' else 19 if c in ('last','delete_error') else 16
    stopped = c in faults|producer
    user = 7 if c in faults else 0
    reason = 0 if c in producer|{'signalled','successor'} else 70 if c=='read' else 79
    assert r['operation']==op and r['reason']==reason
    assert r['tag']==(128 if c in producer else op)
    assert r['expected']==int(op==16 and c not in producer|{'successor'})
    assert r['resumed']==(c in normal|{'read'})
    assert r['injected']==int(stopped or c=='read') and r['stopped']==int(stopped)
    assert r['final']==(0xc7 if c in faults else 0xc0 if c in producer else 0)
    assert r['user']==user and r['restored']==user
    assert r['prefixes']==(0 if c in producer else 2 if c in {'before','after','repeat'} else 1)
    assert r['assoc']==r['pds']==r['dma']==int(not stopped)
    assert r['deletes']==int(c in {'tail','signalled','absent','after','repeat','read'})
    assert r['queue']==(c in {'before','failed','close_error'})

matrix = set()
def add(points, entry='1ff8', vector='4c03', key='A', absent=False, repeat=False):
    for point in points.split():
        for tail in (True,False):
            matrix.add((entry,point,vector,key,absent,repeat,tail))

add('ffff ff00 6c70 6c71')
add('6c70 6c71',key='R')
for vector in ('4c03','4c0f'):
    add('4c5b 4c64 4c67 4c6d 4c78 4c7b 4c90 5836',vector=vector)
add('4c67 4c90',vector='4c0f',absent=True)
add('4c67',repeat=True)
for entry in ('1f93','1fb2'):
    add('ffff 4c64 4c67 4c78 4c7b',entry,'4c0f')
assert len(matrix)==70
for r in rows('observed'):
    ident = tuple(r[k] for k in 'entry point vector key absent repeat tail'.split())
    matrix.remove(ident)
    entry,p,v,key,absent,repeat,tail = ident
    operation = {'1f93':15,'1fb2':20,'1ff8':16 if tail else 19}[entry]
    aux = entry!='1ff8'
    events = [e.split() for e in r['events']]
    pcs = [e[0] for e in events]
    assert pcs[0]==entry and int(events[0][1])==operation
    assert events[0][4:6]==['7','0']
    assert events[pcs.index('4c5b')][4:6]==['7','135']
    calls = [int(e[2]) for e in events if e[0]=='6000']
    end,user,tag,hit,second = r['end'].split()
    assert int(hit)==int(p!='ffff') and int(second)==int(repeat)
    fault = p in ('6c70','6c71')
    assert r['bad_sector']==fault
    if fault:
        assert ('0627' if p=='6c70' else '062a') in pcs
        if key=='A':
            assert pcs.index('6ce2') < pcs.index('0000') < pcs.index('4c1d')
            assert pcs.index('4c1d') < pcs.index('4c67')
    if p.startswith('4c'):
        assert pcs.index(p)<pcs.index('4c1d')
    if p=='ffff' or key=='R':
        assert end=={'1f93':'1f96','1fb2':'1fb5','1ff8':'1fff'}[entry]
        assert int(tag)==(0 if aux else operation)
        assert calls==[32,operation,32]
    elif p=='5836':
        assert end=='1e03' and int(tag)==(operation if v=='4c03' else 0)
        assert calls.count(19)==int(not tail or v=='4c0f')
    else:
        assert end=='4c1b' and tag=='199' and '1e03' not in pcs
        assert calls.count(operation)==int(p not in ('4c5b','4c64'))
        assert calls.count(32)==2-int(p=='4c5b')-int(repeat or p=='4c78')
        assert not any(e[0]=='5836' and int(e[5])==operation for e in events)
    assert int(user)==7
    assert r['queue']==(aux or p in ('4c5b','4c64') or (p=='6c70' and key=='A')
                        or (tail and not (p=='5836' and v=='4c0f')))
assert not matrix
print('40 links, 25 ordinary boots, 13 cancellation and 70 producer probes verified')
