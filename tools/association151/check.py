"""Check fresh qualification rows, including complete protected overlay bytes."""
from pathlib import Path
import json, sys, hashlib, os
if not __debug__:raise SystemExit('Enable Python assertions')
root=Path(sys.argv[1])
required={'native-cpmsim':8,'matrix-romwbw':8,'overlay-cpmsim':7,
          'overlay-romwbw':9,'neighbors-cpmsim':4,'neighbors-romwbw':4,'ansi-cpmsim':1,'ansi-romwbw':1,'warm-cpmsim':5,'warm-romwbw':4,
          'repeated-cpmsim':4,'repeated-romwbw':4,
          'cancel-cpmsim':4,'cancel-romwbw':4,'cross-cpmsim':3,'cross-romwbw':3}
count=traces=guard_traces=0
for name,expected in required.items():
 rows=[json.loads(s) for s in (root/(name+'.jsonl')).read_text().splitlines()]
 assert len(rows)==expected,(name,len(rows),expected)
 if name in ('native-cpmsim','matrix-romwbw'):
  profiles={'factory-mms','factory-63','63-tcap','factory-62' if name=='native-cpmsim' else '62-basic'}
  assert {(r['profile'].split('/')[0],r['mode']) for r in rows}=={(p,m) for p in profiles for m in ('c','direct')}
  assert all(r['size']==8 and r['exit']=='RET' and r['repetitions']==1 for r in rows)
 for r in rows:
  assert 'error' not in r,(name,r)
  image=root/'matrix'/r['profile']/'drivers.img'
  if image.exists():assert hashlib.sha256(image.read_bytes()).hexdigest()==r['sha256'],(name,r)
  if name.startswith('warm-'):assert r['exit']=='JP 0'
  if name.startswith('repeated-'):assert r['repetitions']==3 and r['editing']
  if name.startswith('cancel-'):assert r['cancel']
  if name.startswith('ansi-'):assert r['ansi'] and r['size']==255
  assert r['return'].lstrip('\r').startswith('A4') and r['next'].lstrip('\r').startswith('A4'),(name,r)
  assert 'BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1') in r.get('version',r['tail']),(name,r)
  if r.get('cross'):assert r.get('location')=='HERE=A4',(name,r)
  if not r.get('cancel'):
   assert r['count']==r['size'] and r['file']=='FILE OK',(name,r)
  seq=[bytes.fromhex(t.split()[2]) for t in r.get('trace',[])]
  if seq:
   assert all(len(a)==512 for a in seq)
   # Saved drive/user must remain intact even through cleanup. Only the
   # synthetic S input fixture may clear its queue flag on restoration.
   state={0x122} if r['mode']=='s' else set()
   for a in seq[1:]:
    if r['mode']=='s':assert a[0x122] in (seq[0][0x122],0),(name,r)
    assert all(x==y or i in state for i,(x,y) in enumerate(zip(seq[0],a))),(name,r)
   assert any(t.startswith('4903 ') or t.startswith('1c03 ') for t in r['trace']),r
   has_guards=all(len(t.split())==4 for t in r['trace'])
   if name.startswith('neighbors-'):
    assert has_guards and r.get('location')=='HERE=A4',(name,r)
   if has_guards:
    guards=[bytes.fromhex(t.split()[3]) for t in r['trace']]
    assert all(len(g)==6 and g==guards[0] for g in guards),(name,r)
    guard_traces+=len(guards)
   traces+=len(seq)
  if name.startswith('overlay-') and r['mode']!='direct':assert seq,(name,r)
  count+=1
for name in ('queues-cp','queues-rc'):
 rows=[json.loads(s) for s in (root/(name+'.jsonl')).read_text().splitlines()]
 assert {r['case'] for r in rows}=={'native','commit','open-abort','closed-abort'}
 assert len(rows)==4 and all(r['queue_absent'] and r['return_location']=='A4' for r in rows)
print(json.dumps(dict(input_runs=count,overlay_snapshots=traces,neighbor_jump_snapshots=guard_traces,queue_cases=8),sort_keys=True))
