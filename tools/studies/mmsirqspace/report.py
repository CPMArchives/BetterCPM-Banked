"""Reuse the prior switcher checks with two new paired boot profiles."""
from pathlib import Path as P
from collections import Counter
import os
from layout import build
assert __debug__
parent=P('mmsirqswitch/report.py')
s=parent.read_text()
def change(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
change("('ig0','ig1','ig2','igb','igp')","('ia1','ia2')")
change("==2\n    assert all(x in data","==(3 if kind=='ia2' else 2)\n    assert all(x in data")
change("('ig0','ig1')","('ia1','ia2')")
change("if kind=='ig1':","if kind in ('ia1','ia2'):")
change("10 boots passed routing checks. Inspect overruns separately.","4 boots passed routing checks.")
exec(compile(s,str(parent),'exec'),{})
helper,landing=build()
for kind in ('ia1','ia2'):
 for v in ('cp','rc'):
  log=(P(os.environ['SAFE'])/kind/v).read_text()
  assert ('\ncold\ndetect\nadmtst\ndetect\nbig\nwide\n' in log)==(kind=='ia2')
 d=P(f'integrate-{kind}rc-rc-single-fit/rc')
 assert (d/'helper.bin').read_bytes()==helper and (d/'landing.bin').read_bytes()==landing
 rows=[tuple(int(x,16) for x in line.split()) for line in (d/'writes').read_text().splitlines()]
 # Installer LDIR copies the two blocks in order. Include physical aliases.
 start=rows.index((0xf603,helper[0x203],0xcc09,3))
 assert all(not (0xf61b<=a<0xf63c or 0xfd00<=a<0xfd7a) for a,*_ in rows[:start])
 assert rows[start:start+61]==[(a,helper[a-0xf400],0xcc09,3) for a in range(0xf603,0xf640)]
 start+=61
 assert rows[start:start+150]==[(a,landing[a-0xfd00],0xcc14,3) for a in range(0xfd00,0xfd96)]
 assert [a for a,*_ in rows[start:start+202]]==list(range(0xfd00,0xfdca))
 runtime=rows[start+202:]
 assert any(a==0xfca2 and val==90 for a,val,*_ in runtime)
 assert all(a<0xfcc2 or a>=0xfd00 for a,*_ in runtime)
 used=[(a,pc,bank) for a,val,pc,bank in runtime if not 0xfca2<=a<0xfcc2]
 allowed=[(0xfd74,0xfd1b,3),(0xfd75,0xfd1b,3),(0xfd68,0xfd24,3),(0xfd73,0xfd31,3),(0xfd73,0xfd62,3)]
 assert used and used==allowed*(len(used)//5)
 assert [val for a,val,*_ in runtime if a==0xfd73]==[1,0]*(len(used)//5)
 print(kind,'writes after install',len(runtime),'guard/stack',len(runtime)-len(used),'bridge state writes',len(used),'unexpected 0')
 print('writes per state address',dict(Counter(hex(a) for a,pc,bank in used)))
