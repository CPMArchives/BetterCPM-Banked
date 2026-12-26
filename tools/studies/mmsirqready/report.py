"""Reuse the ABI and timing fixtures, then check actual memory at EI fetch."""
from pathlib import Path as P
import os
assert __debug__
kinds=('rz0','rz1','rz2','rzr','rzb','rzs','rzd','rze','rxi','rxw','rxu','rpa','rps','rp0','rpr','rpb','rpu')
parent=P('mmsirqswitch/report.py')
s=parent.read_text()
def change(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
change("('ig0','ig1','ig2','igb','igp')",repr(kinds))
change("==2\n    assert all(x in data","==(3 if kind in ('rzr','rpr') else 2)\n    assert all(x in data")
change("('ig0','ig1')","('rz0','rz1','rz2','rzr','rp0','rpr')")
change("kind=='igb'","kind in ('rzb','rpb')")
change("kind=='igp'","kind in ('rzs','rxw','rps')")
change("if kind=='ig0':assert first['read'][0]==[67,2003]","if kind in ('rzd','rxi','rpa'):assert first['read'][0][0]==65")
change("if kind=='ig1':","if kind in ('rz0','rz1','rz2','rzr','rp0','rpr'):")
change('[65,496]','[65,489]')
change('396,0xfd3f','389,0xfd3e')
change("{'ig0':2}.get(kind,0)","0")
change("10 boots passed routing checks. Inspect overruns separately.","34 boots passed routing checks.")
change("    if v=='rc':\n        steps=", "    if v=='rc' and kind not in ('rxu','rpu'):\n        steps=")
change('    if bad:\n        assert all(not o', "    if bad or kind in ('rxu','rpu'):\n        assert all(not o")
exec(compile(s,str(parent),'exec'),{})
for kind in kinds:
 d=P(f'integrate-{kind}rc-rc-single-fit/rc')
 pre=kind.startswith('rp')
 if pre:
  assert 'with pre-save and scratch 511' in (P(os.environ['SAFE'])/kind/'rc').read_text()
  assert '01 17 00' in (d/'boot-study-rc63.install.lst').read_text()
  assert 'irq banked size 59' in (P(os.environ['SAFE'])/kind/'rc').read_text()
 for v in ('cp','rc'):
  log=(P(os.environ['SAFE'])/kind/v).read_text()
  assert ('\ncold\ndetect\nadmtst\ndetect\nbig\nwide\n' in log)==(kind in ('rzr','rpr'))
 br=(d/'new.bin').read_bytes()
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
 assert used==[(0xfd6a,0xfd23,3),(0xfd77,0xfd30,3),(0xfd77,0xfd63,3)]*(len(used)//3)
 groups=[]
 for line in (d/'book').read_text().splitlines():
  r=[int(x,10 if j in (0,7,8,9,10) else 16) for j,x in enumerate(line.split())]
  if r[1]==5:groups.append([])
  groups[-1].append(r)
 ops=(d/'events').read_text().split('op ')[1:]
 assert len(ops)==len(groups)==(29 if kind in ('rzb','rpb') else 27)
 gaps=[];pending=0;overlap=0;floor=0x7000
 for j,(op,grp) in enumerate(zip(ops,groups)):
  st=[list(map(int,x.split()[1:])) for x in op.splitlines() if x.startswith('step ')]
  def at(pc):
   one=[r for r in grp if r[1]==pc]
   assert len(one)==1,(kind,j,pc,one)
   return one[0]
  if pre:
   assert any(r[1]==0x1e36 and r[5:7]==[64,63] for r in st)
   assert any(r[1]==0x57f7 and r[5:7]==[50,63] for r in st)
   overlap+=sum(r[1]==0xf61b and r[5]==64 for r in st)
   floor=min([floor]+[r[2] for r in st if 0x6000<=r[2]<0x7000])
  entry=at(5)
  api=at(0x206d)
  assert api[7:11]==[1,0,64,55]
  if len(api)>11:assert bool(api[15]&64)==(kind not in ('rxu','rpu'))
  if kind in ('rxu','rpu'):
   assert not any(r[4] or r[3]==2 for r in st)
   assert not any(0x1565<=r[1]<0x1598 for r in grp)
   continue
  mask=at(0xfd66)
  assert mask[2:5]==[0xfc22,0xfd,0]
  assert not any(r[4] and r[2] in (0xfd53,0xfd55) for r in st)
  first=next(r for r in st if r[0]>mask[0] and r[4])
  ei=at(0x157c if pre else {'rz0':0x1583,'rz1':0x158d,'rxi':0x1589}.get(kind,0x1581))
  assert ei[2:4]==[0x20ff,0xfd] and ei[7:11]==[2,0,64,55]
  assert first[:5]==[ei[0]+4,ei[1]+1,0x20ff,2,1]
  assert ei[5]==entry[3]
  if kind=='rz0':assert ei[4]==0
  else:assert ei[4]==1 and ei[6]==entry[2]
  if pre:
   assert mask[6]==entry[2] and mask[11:13]==mask[13:15]==entry[11:13]
   assert ei[11:13]==ei[13:15]==entry[11:13]
  if kind in ('rxi','rxw','rps','rpa'):
   assert ei[3]==253 and ei[5]==7*(j+1)
   assert ei[11:13]==entry[11:13]==[ei[5]*256+53,ei[5]*256+210]
   assert (ei[11:13]==ei[13:15])==(kind!='rxw')
  gaps.append(first[0]-mask[0])
  if any(r[1]==0xfdc3 and r[0]==first[0]+23 for r in grp):pending+=1
 if kind in ('rxu','rpu'):
  print(kind,len(groups),'A3 requests stayed disabled')
  continue
 assert set(gaps)=={227 if pre else dict(rz0=256,rz1=300,rxi=291).get(kind,251)}
 if kind in ('rzd','rxi','rpa'):assert pending==6
 if pre:
  print('pre-save window interrupts',overlap,'min observed bank-zero SP',hex(floor))
  if kind=='rps':assert overlap>0
 print(kind,len(gaps),'handoffs',gaps[0],'T, through delay',gaps[0]+(7 if kind=='rz0' else 4),'T, immediate interrupts',pending)
