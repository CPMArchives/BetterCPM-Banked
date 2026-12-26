"""From tools/studies, supply the disposable run suffix."""
from pathlib import Path as P
import subprocess as sp,sys
print('''# Q9 maximum allocation results

Z80 intervals converted to milliseconds at 7.372 MHz. The trace includes the private gateway and markers. The two cycles agreed on every measured interval. Free and maximum are shown in 128-byte units as well as exact maximum bytes.

| Fixture | Free | Max | Max bytes | cp scan | cp suffix | cp tail | RC scan | RC suffix | RC tail |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|''')
cases=None
timings=[]
raw=[]
for v in ('cp','rc'):
 for x in ('scan','suffix','tail'):
  d=P('max-'+v+'-'+x+'-'+sys.argv[1])/v
  out=sp.check_output([sys.executable,str(P('mmsmax/check.py').resolve()),v,x],cwd=d,text=True)
  data=(d/'cases.txt').read_text().splitlines()
  if cases is None:cases=data
  assert cases==data and len(cases)==15
  timings.append(list(map(int,out.split()[3:])))
  raw.append('## '+v+' '+x+'\n\n~~~text\n'+out+(d/('boot-study-'+v+'63.trace')).read_text()+'~~~')
for i,row in enumerate(cases):
 marker,free,n,what=row.split(' ',3)
 print('|',what,'|',free,'|',n,'|',int(n)*128,'|',' | '.join(f'{t[i]/7372:.3f}' for t in timings),'|')
print('\n## Additional model check\n')
print(sp.check_output([sys.executable,'mmsmax/model.py'],text=True))
print('## Traces\n\nEven markers 210 through 238 start each query in table order. The following odd marker gives elapsed T-states in column two. Other fields are inherited monitor diagnostics.\n')
print('\n\n'.join(raw))
