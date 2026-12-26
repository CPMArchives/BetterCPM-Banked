"""Apply the existing guest checks with the new address bounds, then compare timings."""
import sys
from pathlib import Path as P
sys.path.insert(0,'mmscounts')
baseline=P('mmsbulkio',sys.argv.pop(2)+'.txt').read_text()
src=P('mmscounts/report.py').read_text()
start=src.index("  print('service bytes added'")
src=src[:start]+"""  limit=0x4000 if v=='rc' else 0x8000
  assert 'dispatch 0x20a3' in build and 0x20a3<end<=0x4000
  log=base.with_suffix('.log').read_text('latin1').splitlines()
  assert log.index('NO SLOT')<log.index('DISC unavailable')<log.index('DISC API 1.0')<log.index('RECLAIM OK')
  print('NO SLOT before discovery and RECLAIM OK after wide')
  print('former 7268 bytes checked, dispatch through overlay',end-0x20a3,'tail',limit-end)
"""+src[src.index("  lst=base",start):]
src=src.replace("assert end <= (0x15b8 if v=='cp' else 0x1600)","assert end<=limit")
src=src.replace("print('PASS')",'''  control=baseline.split('\\n'+key+'\\n' if key!='cpoff' else 'cpoff\\n')[1]
  ref=[r.split() for r in control.splitlines() if r.startswith(('FILL ','COPY '))][:27]
  assert len(ref)==27
  ends=[r.split() for r in events.decode().splitlines() if r.startswith('end ')]
  assert [r[2:] for r in ends]==[r[5:8] for r in ref]
  for phase in phases:
   assert phase+' 47 operations T '+str(sum(t for j,t in measure[key,phase]))+' ' in control
  print('Bulk elapsed, pending, mask and mixed totals match control')
print('PASS')''')
exec(src)
