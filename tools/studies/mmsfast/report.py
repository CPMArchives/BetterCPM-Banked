"""Usage: python3 report.py /path/to/disposable/studies"""
import sys,re
from pathlib import Path
assert __debug__
root=Path(sys.argv[1])
details=[]
print('''# G32 comparison

Column units are bytes and guest T-states. See README for workload definitions.

| Profile | Layout | Fixed | Services | First 224 | Shifted 224 | Returned | Last | Ten reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|''')
for v in ['cp','rc']:
 for m in ['control','fast','planes']:
  for k in ['','collision']+(['edge'] if m!='control' else []):
   p=root/(k+m+v)/v
   t='boot-study-'+v+'63'
   x=(p/'x').read_text()
   log=(p/(t+'.log')).read_bytes()
   assert x.rstrip().endswith('PASS '+t) and b'MMS FAIL' not in log
   assert b'TPA 64512 bytes' in log and log.count(b'PASS 64512 through FCFFh')==(1 if k else 2)
   assert log.count(b'MMS PASS')==(1 if k else 6)
   tr=(p/(t+'.trace')).read_text()
   rows=[list(map(int,line.split()[:4])) for line in tr.splitlines()]
   def ticks(n):
    a=[r[1]-18 for r in rows if r[0]==n]
    assert len(a)==(1 if k else 2) and len(set(a))==1,(p,n,a)
    return a[0]
   fixed=int(re.search(r'^size (\d+)',x,re.M)[1])+(7 if v=='rc' else 0)
   bank=int(re.search(r'^bank (\d+)',x,re.M)[1])
   assert fixed<=512 and bank<=2048
   if not k:
    for msg in (b'Image offline',b'Drive assignments saved',b'Z80HDB USB test disk'):
     assert log.count(msg)>=2
    assert all(r[2:]==[0,0] for r in rows if r[0]==201)
    for i in (211,221,222,237,240):ticks(i)
    vals=[fixed,bank,ticks(233),ticks(243),ticks(235),ticks(239)]
   elif k=='edge':ticks(231)
   else:
    ticks(248)
    print('| '+' | '.join(map(str,[v,m,*vals,ticks(247)]))+' |')
   details.append(f'\n## {v} {m} {k or "normal"}\n\n~~~\n'+x+tr+'~~~')
print('\n'.join(details))
