"""From tools/studies, run with the same disposable suffix as test.sh."""
from pathlib import Path as P
import subprocess as sp,sys
assert __debug__
print('''# INFO and QUERY measurements

Time in ms at an illustrative 7.372 MHz from Z80 T-states. Includes markers, gateway and client overhead. These are emulator measurements. cp size precedes padding and its helper. RC size includes the transfer overlay. Each pair of cycles agreed on all timed intervals.

| Platform | Build | Bytes | Margin | Empty INFO | Reserved QUERY | Fresh QUERY | Cached QUERY | Full INFO | 1024 INFO | Recent | Prior | 37 runs |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|''')
raw=[]
for v in ('cp','rc'):
 for x in ('packed','wide','tight','lean','regress','proof','repeat'):
  d=P('report-'+v+'-'+x+'-'+sys.argv[1])/v
  out=sp.check_output([sys.executable,str(P('mmsreport/check.py').resolve()),v,x],cwd=d,text=True)
  trace=(d/('boot-study-'+v+'63.trace')).read_text()
  if x in ('packed','wide','tight','lean'):
   used=int(out.split()[2])
   times=list(map(int,out.split()[4:]))
   assert len(times)==9
   print('|',v,'|',x,'|',used,'|',(0xbc6 if v=='cp' else 3072)-used,'|',' | '.join(f'{i/7372:.3f}' for i in times),'|')
  raw.append('## '+v+' '+x+'\n\n~~~text\n'+out+trace+'~~~')
print('\n## Arithmetic verification\n')
print(sp.check_output([sys.executable,'mmsreport/length.py'],text=True))
print('## Traces\n\nDirect reporting clients use marker pairs 210–227 in table column order. The second column of each odd marker is T-states since the preceding marker. Regression clients use the mmsscarce main workload markers. Other columns retain emulator diagnostics.\n')
print('\n\n'.join(raw))
