"""Verify the incident evidence, not the behavior desired after a repair."""
from pathlib import Path
import json,sys,hashlib
data=Path('docs/engineering/evidence/banked15-association/runs.jsonl')
rows=[json.loads(x) for x in data.read_text().splitlines()]
assert __debug__ and len(rows)==32
for row in rows:
 if len(sys.argv)>1:
  disk=Path(sys.argv[1])/row['profile']/'drivers.img'
  assert hashlib.sha256(disk.read_bytes()).hexdigest()==row['sha256']
 assert row['file']=='FILE OK'
 if row['mode']=='direct':
  assert row['next'].startswith('\rA4>') and 'BetterCP/M Banked' in row['tail']
 if row['mode'] in ('b','c') and row['size']==8:
  assert '!]' in row['tail'] and 'return' not in row
  if 'cpmsim' in row['profile']:assert 'HALT' in row['tail']
for machine in ('cpmsim','romwbw'):
 runs=[r for r in rows if r['profile'].endswith('/'+machine)]
 for mode in ('c','direct'):
  assert len({r['profile'] for r in runs if r['mode']==mode and r['size']==8 and not r['observer'] and r['exit']=='RET'})==4
 assert any(r['exit']=='JP 0' and r['mode']=='c' for r in runs)
 for mode in ('b','c','s'):
  trace,=[r['trace'] for r in runs if r['observer'] and r['size']==8 and r['mode']==mode]
  assert any(s.startswith('4c18 01 1d0e13cd05003a201d5f') for s in trace)
  assert any(s.startswith('1d05 02 ff087878787878787878') for s in trace)
 trace,=[r['trace'] for r in runs if r['mode']=='c' and r['size']==255]
 assert any(s.startswith('1d51 ') and s.endswith('787878 787878') for s in trace)
print('Verified 32 observations including eight matched direct and associated pairs')
