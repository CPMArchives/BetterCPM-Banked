"""Reuse the ABI and timing fixtures, then check actual memory at EI fetch."""
from pathlib import Path as P
import os
assert __debug__
kinds=('e0m','e02','e0r','e0b','e0s','e0a','e0u','e0p')
parent=P('mmsirqswitch/report.py')
s=parent.read_text()
def change(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
change("('ig0','ig1','ig2','igb','igp')",repr(kinds))
change("==2\n    assert all(x in data","==(3 if kind=='e0r' else 2)\n    assert all(x in data")
change("('ig0','ig1')","('e0m','e02','e0r')")
change("kind=='igb'","kind=='e0b'")
change("kind=='igp'","kind=='e0s'")
change("if kind=='ig0':assert first['read'][0]==[67,2003]","if kind=='e0a':assert first['read'][0][0]==65")
change("if kind=='ig1':","if kind in ('e0m','e02','e0r'):")
change('[65,496]','[65,489]')
change('396,0xfd3f','389,0xfd3e')
change("{'ig0':2}.get(kind,0)","0")
change("10 boots passed routing checks. Inspect overruns separately.","16 boots passed routing checks.")
change("    if v=='rc':\n        steps=", "    if v=='rc' and kind!='e0u':\n        steps=")
change('    if bad:\n        assert all(not o', "    if bad or kind=='e0u':\n        assert all(not o")
# All six e0p bursts begin after the early handler gives way to the MMS receiver.
change("assert starts and len(starts)==len(ends)", "assert bool(starts)==(kind!='e0p') and len(starts)==len(ends)")
exec(compile(s,str(parent),'exec'),{})
for kind in kinds:
 d=P(f'integrate-{kind}rc-rc-single-fit/rc')
 fixed,hook,irq=506,24,92
 marked=kind=='e0m'
 trace=[line.split() for line in (d/'routes').read_text().splitlines()]
 normal=[0,0]
 entered=0
 for i,(t,pc,sp,ret,opcode,installed) in enumerate(trace):
  if pc=='13ed':
   assert (sp,ret)==('6ffe','4017'),(kind,i,sp,ret)
   assert opcode==installed==('32' if marked else '31')
   after=trace[i+1]
   assert after[1]==('4028' if marked else '57ec')
   assert after[2]=='fc20'
   if not marked:assert (int(after[0])-int(t)-88)%197==0
   entered+=1
  if pc=='4028':
   after=trace[i+1]
   assert opcode=='c3' and sp==after[2]=='fc20'
   if marked and after[1]=='57ec':
    assert trace[i-1][1]=='13ed'
    continue
   assert after[1]=='fb5b'
   live=int(installed!='00')
   expect=(37 if live else 20) if marked else 10
   assert int(after[0])-int(t)==expect
   normal[live]+=1
 assert min(normal)>0 and entered==sum(r[1]=='57ec' for r in trace)>1000
 print(kind,'MMS entries',entered,'ordinary before/after install',*normal,'T',('20/37' if marked else '10/10'))
 rc=(P(os.environ['SAFE'])/kind/'rc').read_text()
 assert f'with pre-save and scratch {fixed}' in rc
 assert f'01 {hook:02x} 00' in next(x for x in (d/'boot-study-rc63.install.lst').read_text().splitlines() if 'PLIMIT-PATCH' in x)
 assert f'irq banked size {irq} ' in rc
 for v in ('cp','rc'):
  log=(P(os.environ['SAFE'])/kind/v).read_text()
  assert ('\ncold\ndetect\nadmtst\ndetect\nbig\nwide\n' in log)==(kind=='e0r')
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
 assert len(ops)==len(groups)==(29 if kind=='e0b' else 27)
 pairs=[tuple(map(int,x.split()[2:])) for x in (d/'pages').read_text().splitlines()]
 route=[(52,50),(50,64)]
 for _ in ops:
  assert pairs[:len(route)]==route
  del pairs[:len(route)]
  if pairs[:1]==[(64,52)]:pairs.pop(0)
 assert not pairs
 print(kind,'low page writes to API',len(route),'fixed',fixed,'hook',hook,'banked',irq)
 gaps=[];pending=0;overlap=0;floor=0x7000
 for j,(op,grp) in enumerate(zip(ops,groups)):
  st=[list(map(int,x.split()[1:])) for x in op.splitlines() if x.startswith('step ')]
  def at(pc):
   one=[r for r in grp if r[1]==pc]
   assert len(one)==1,(kind,j,pc,one)
   return one[0]
  assert any(r[1]==0x1e36 and r[5:7]==[64,63] for r in st)
  assert any(r[1]==0x4028 for r in st)==marked
  overlap+=sum(r[1]==0xf61b and r[5]==64 for r in st)
  floor=min([floor]+[r[2] for r in st if 0x6000<=r[2]<0x7000])
  entry=at(5)
  api=at(0x206d)
  assert api[7:11]==[1,0,64,55]
  if len(api)>11:assert bool(api[15]&64)==(kind!='e0u')
  if kind=='e0u':
   assert not any(r[4] or r[3]==2 for r in st)
   assert not any(0x1565<=r[1]<0x1598 for r in grp)
   continue
  mask=at(0xfd66)
  assert mask[2:5]==[0xfc22,0xfd,0]
  assert not any(r[4] and r[2] in (0xfd53,0xfd55) for r in st)
  first=next(r for r in st if r[0]>mask[0] and r[4])
  ei=at(0x157c)
  assert ei[2:4]==[0x20ff,0xfd] and ei[7:11]==[2,0,64,55]
  assert first[:5]==[ei[0]+4,ei[1]+1,0x20ff,2,1]
  assert ei[5]==entry[3]
  assert ei[4]==1 and ei[6]==entry[2]
  assert mask[6]==entry[2] and mask[11:13]==mask[13:15]==entry[11:13]
  assert ei[11:13]==ei[13:15]==entry[11:13]
  if kind in ('e0a','e0s','e0p'):
   assert ei[3]==253 and ei[5]==7*(j+1)
   assert ei[11:13]==entry[11:13]==[ei[5]*256+53,ei[5]*256+210]

  gaps.append(first[0]-mask[0])
  if any(r[1]==0xfdc3 and r[0]==first[0]+23 for r in grp):pending+=1
 if kind=='e0u':
  print(kind,len(groups),'A3 requests stayed disabled')
  continue
 assert set(gaps)=={205}
 if kind=='e0a':assert pending==0
 if kind=='e0p':assert pending==6
 print('system interrupts on low page 64',overlap,'min observed bank-zero SP',hex(floor))
 print(kind,len(gaps),'handoffs',gaps[0],'T, through delay',gaps[0]+4,'T, immediate interrupts',pending)
