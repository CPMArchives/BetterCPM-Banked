"""Run in tools/studies, with disposable run suffix in argv[1]."""
from pathlib import Path as P
import subprocess as sp,sys
print('''# Q9 accounting measurements

Milliseconds at an illustrative 7.372 MHz. Markers include gateway, probe and caller overhead. Each pair of cycles agreed exactly on the timed intervals. First FREE releases the 37-run object. Small FREE releases a 128-byte object. The 1,024-object INFO snapshot uses variable sizes.

| Profile | Method | INFO empty | INFO 1024 | INFO full | 1024 ALLOC equal | FREEALL equal | 1024 ALLOC varied | FREEALL varied | Small FREE | Fragmented FREE | Oversize refusal |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|''')
raw=[]
for v in ('cp','rc'):
 for variant in ('count','hybrid','scan','audit'):
  d=P('acct-'+v+'-'+variant+'-'+sys.argv[1])/v
  result=sp.check_output([sys.executable,str(P('mmsaccount/check.py').resolve()),v,variant],cwd=d,text=True)
  a=list(map(int,result.split()[3:]))
  print('|',v,'|',variant,'|',' | '.join(f'{a[i]/7372:.3f}' for i in [3,0,4,5,6,7,8,10,1,2]),'|')
  base=d/('boot-study-'+v+'63')
  trace=base.with_suffix('.trace').read_text()
  raw.append('## '+v+' '+variant+'\n\n~~~text\n'+result+trace+'~~~')
print('''
## Raw emulator traces

Each verified row gives T-states in order for INFO at 1,024 objects, fragmented FREE, oversize refusal, empty INFO, full INFO, equal allocations and cleanup, varied allocations and cleanup, then six individual frees. Trace columns one and two are marker and elapsed T-states since previous marker. Other columns are inherited emulator instrumentation.
''')
print('\n\n'.join(raw))
