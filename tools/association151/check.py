"""Check fresh qualification rows, including complete protected overlay bytes."""
from pathlib import Path
import json, sys
root=Path(sys.argv[1])
required={'native-cpmsim':8,'matrix-romwbw':8,'overlay-cpmsim':7,
          'overlay-romwbw':9,'warm-cpmsim':5,'warm-romwbw':4,
          'repeated-cpmsim':4,'repeated-romwbw':4,
          'cancel-cpmsim':4,'cancel-romwbw':4,'cross-cpmsim':3,'cross-romwbw':3}
count=traces=0
for name,expected in required.items():
 rows=[json.loads(s) for s in (root/(name+'.jsonl')).read_text().splitlines()]
 assert len(rows)==expected,(name,len(rows),expected)
 for r in rows:
  assert 'error' not in r,(name,r)
  assert r['return'].startswith('\rA4') and r['next'].startswith('\rA4'),(name,r)
  assert 'BetterCP/M Banked' in r['tail'],(name,r)
  if not r.get('cancel'):
   assert r['count']==r['size'] and r['file']=='FILE OK',(name,r)
  seq=[bytes.fromhex(t.split()[2]) for t in r.get('trace',[])]
  if seq:
   assert all(len(a)==512 for a in seq)
   # Saved drive/user must remain intact even through cleanup. Only the
   # queue flag and temporary service-user byte may change in S mode.
   state={0x122,0x1c3} if r['mode']=='s' else set()
   for a in seq[1:]:
    assert all(x==y or i in state for i,(x,y) in enumerate(zip(seq[0],a))),(name,r)
   assert any(t.startswith('4903 ') or t.startswith('1c03 ') for t in r['trace']),r
   traces+=len(seq)
  if name.startswith('overlay-') and r['mode']!='direct':assert seq,(name,r)
  count+=1
for name in ('queues-cp','queues-rc'):
 rows=[json.loads(s) for s in (root/(name+'.jsonl')).read_text().splitlines()]
 assert {r['case'] for r in rows}=={'native','commit','open-abort','closed-abort'}
 assert len(rows)==4 and all(r['queue_absent'] and r['return_location']=='A4' for r in rows)
print(json.dumps(dict(input_runs=count,overlay_snapshots=traces,queue_cases=8),sort_keys=True))
