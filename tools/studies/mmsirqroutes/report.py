"""Check guest markers before normalizing instrumentation for inherited ABI checks."""
from pathlib import Path as P
import os
assert __debug__
kinds=('f0t','g0p','g0d','g0s','h0n','g0o','g0m')
for v in ('cp','rc'):
 for k in kinds:
  d=P(f'integrate-{k}{v}-{v}-single-fit')/v
  m=[int(r.split()[0]) for r in (d/f'boot-study-{v}63.trace').read_text().splitlines()]
  rounds=7 if k in ('g0s','h0n') else 1
  observer=k in ('g0m','g0o')
  depth=2 if k=='g0d' else 1
  pairs=0 if k=='f0t' else 47 if observer else 42*rounds
  edges=[x for x in m if x in (203,255)]
  assert edges==([203]*depth+[255]*depth)*pairs,(v,k,len(edges))
  assert 252 not in m and m.count(237)==int(observer)
  if observer:
   i=m.index(237)
   assert m[i-3:i+2]==[223,203,255,237,250]
  if k=='h0n':
   assert [x for x in m if x in (225,226)]==sum(([225]*i+[226] for i in range(1,8)),[])
  assert m.count(201)==m.count(202)==4+rounds
  log=(P(os.environ['SAFE'])/k/v).read_text().splitlines()
  for cmd in ('chain','rsx unload tick','rsx load counter'):
   assert log.count(cmd)==rounds
  clean=[x for x in m if x not in (203,255,237)]
  calls=[clean[i-1]-210 for i,x in enumerate(clean) if x==250]
  assert all(calls.count(n)>=3+rounds for n in range(15))
  print(v,k,'chain runs',rounds,'post returns',len(edges)//2,'diagnostic releases',m.count(237),'NDR snapshots',m.count(226))
src=P('mmsirqdirect/report.py').read_text()
src=src[:src.index('kinds=')]+'kinds='+repr(kinds)+'\n'+src[src.index('parent='):]
src=src.replace("('e0m','e02','e0r')",repr(kinds)).replace("marked=kind=='e0m'","marked=kind=='g0m'")
src=src.replace("16 boots passed","14 boots passed")
src=src.replace('exec(compile(s,',"""change('calls=[marks[j-1]-210 for j,x in enumerate(marks) if x==250]', 'clean=[x for x in marks if x not in (203,255,237)]\\n    calls=[clean[j-1]-210 for j,x in enumerate(clean) if x==250]')
exec(compile(s,""")
exec(compile(src,'mmsirqdirect/report.py','exec'),{})
