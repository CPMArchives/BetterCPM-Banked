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
assert all(r['symbols'] == links[0]['symbols'] for r in links)
assert links[0]['symbols']['BADMSG']+15 == 0x4ca4
for family in ('release', 'maintenance'):
    assert sum(k.startswith(family+'/') for k in images) == 20


def verify(records, keys):
    assert len(records) == len(keys)
    assert {(r['profile'], r['case']) for r in records} == keys
    for r in records:
        assert r['image'] == images['maintenance/'+r['profile']+'/drivers.img']


normal = {'direct','tail','last','signalled','successor'}
profiles = {'base/cpmsim-63','base/cpmsim-62','tc/cpmsim-63','plain/cpmsim-63','base/romwbw-63'}
stock = rows('stock')
verify(stock, {(p,c) for p in profiles for c in normal})
assert all(r['stock'] and r['resumed'] for r in stock)

observed = rows('cpmsim')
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
    assert r['tag']==(0 if c in producer else op)
    assert r['expected']==int(op==16 and c not in producer|{'successor'})
    assert r['resumed']==(c in normal|{'read'})
    assert r['injected']==int(stopped or c=='read') and r['stopped']==int(stopped)
    assert r['final']==(0xc7 if c in faults else 0)
    assert r['user']==user and r['restored']==(0 if c=='repeat' else user)
    assert r['prefixes']==(0 if c in producer else 2 if c in {'before','after','repeat'} else 1)
    assert r['assoc']==r['pds']==r['dma']==int(not stopped)
    assert r['deletes']==int(c in {'tail','signalled','absent','after','repeat','read'})
    assert r['queue']==(c in {'before','failed','close_error'})
print('40 links, 25 ordinary boots, 13 observed boots verified')
