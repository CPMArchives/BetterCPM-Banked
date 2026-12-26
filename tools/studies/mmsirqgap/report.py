"""Compare handoffs and reuse the parent ABI, queue, TPA and stack checks."""
from pathlib import Path as P
from collections import Counter
import os
assert __debug__
kinds=('gy0','gy1','gy2','gyr','gyb','gys','gyd','gye')
parent=P('mmsirqswitch/report.py')
s=parent.read_text()
def change(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
change("('ig0','ig1','ig2','igb','igp')",repr(kinds))
change("==2\n    assert all(x in data","==(3 if kind=='gyr' else 2)\n    assert all(x in data")
change("('ig0','ig1')","('gy0','gy1','gy2','gyr')")
change("kind=='igb'","kind=='gyb'")
change("kind=='igp'","kind=='gys'")
change("if kind=='ig0':assert first['read'][0]==[67,2003]","if kind in ('gyd','gye'):assert first['read'][0][0]==65")
change("if kind=='ig1':","if kind in ('gy1','gy2','gyr'):")
change('[65,496]','[65,489]')
change('396,0xfd3f','389,0xfd3e')
change("{'ig0':2}.get(kind,0)","0")
change("10 boots passed routing checks. Inspect overruns separately.","16 boots passed routing checks.")
exec(compile(s,str(parent),'exec'),{})
for kind in kinds:
 prior=kind=='gy0'
 fast=kind not in ('gy0','gy1')
 d=P(f'integrate-{kind}rc-rc-single-fit/rc')
 for v in ('cp','rc'):
  log=(P(os.environ['SAFE'])/kind/v).read_text()
  assert ('\ncold\ndetect\nadmtst\ndetect\nbig\nwide\n' in log)==(kind=='gyr')
 br=(d/('br.bin' if prior else 'new.bin')).read_bytes()
 assert len(br)==155 and br[120:]==(d/'br.bin').read_bytes()[120:]
 rows=[tuple(int(x,16) for x in line.split()) for line in (d/'writes').read_text().splitlines()]
 def image(addr,n,pc):
  ins=[(a,b) for a,b,c,w in rows if c==pc and w==3 and addr<=a<addr+n]
  assert [a for a,b in ins]==list(range(addr,addr+n))
  return bytes(b for a,b in ins)
 assert image(0xfd00,122,0xcc14)==br[:122]
 assert image(0xf61b,33,0xcc09)==br[122:]
 runtime=rows[next(j for j,r in enumerate(rows) if r[:3]==(0xfdc9,229,0xcc14))+1:]
 used=[(a,p,w) for a,b,p,w in runtime if not 0xfca2<=a<0xfcc2]
 allowed=([(0xfd74,0xfd1b,3),(0xfd75,0xfd1b,3),(0xfd68,0xfd24,3),(0xfd73,0xfd31,3),(0xfd73,0xfd62,3)] if prior else [(0xfd6a,0xfd23,3),(0xfd77,0xfd30,3),(0xfd77,0xfd63,3)])
 assert used and used==allowed*(len(used)//len(allowed))
 gaps=[];early=0;pending=0;late=0
 for op in (d/'events').read_text().split('op ')[1:]:
  st=[list(map(int,x.split()[1:])) for x in op.splitlines() if x.startswith('step ')]
  mask=[r for r in st if r[1]==(0xfd59 if prior else 0xfd66) and r[6]==63]
  assert len(mask)==1
  m=mask[0]
  assert m[2:5]==[0xfc22,2,1]
  first=next(r for r in st if r[0]>m[0] and r[4])
  assert first[1:]==[0x1584 if fast else 0x158b,0x20ff,2,1,64,55,62]
  gaps.append(first[0]-m[0])
  assert not any(r[4] and r[2] in (0xfd53,0xfd55) for r in st)
  early+=sum(r[1]==0xf61b for r in st)
  late+=sum(r[1]==0xf61b and r[0]>next(x[0] for x in st if x[1]==0xf4a5) for r in st)
  if fast:
   armed=next(r for r in st if r[1]==0x1586 and r[5]==64)
   pending+=sum(first[0]<r[0]<armed[0] and r[1]==0xfdc3 for r in st)
 assert set(gaps)=={549 if prior else 256 if fast else 320}
 print(kind,len(gaps),'handoffs',set(gaps),'T, system IRQs',early,'after RESUME',late,'before ARMED store',pending,'state cycles',len(used)//len(allowed))
 if kind=='gyd':
  assert pending==6
  first=(d/'events').read_text().split('op ')[1]
  assert 'step 2037 64870 64546 2 1 52 63 62' in first
  assert 'step 2293 5508 8447 2 1 64 55 62' in first
  assert 'step 2319 64963 8445 2 0 64 55 62' in first
  assert 'read 65 2359' in first
 if kind=='gys':assert pending==11 and late==19
 if kind=='gye':assert late==6
