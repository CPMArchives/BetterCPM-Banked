"""Use Phase A timing points. Relocate only the transfer counters on trial images."""
from pathlib import Path
import sys,os
p=Path(__file__).resolve().parent.parent/'probe.py'
s=p.read_text()
if 'CONTROL' not in os.environ:
 s=s.replace('==0x5108','==0x5109').replace('==0x5145','==0x5147')
 # 4000h now starts V_EXPAND. Suppress the obsolete validator counter.
 s=s.replace('if(b2 && pos==0x4000)privatev++;','')
if 'DENSE' in os.environ:
 i=s.index('  for c in [')
 j=s.index('   n=len(counter',i)
 commands=['var a=MiXeD','alias hi=echo Hello','hi %A%','var a','alias hi','var a=Z','var /d a','var a','alias /d hi','var /clear']
 commands+=['var a'+str(i)+'=v' for i in range(40)]
 commands+=['echo %a39%','var a0=x','var a39=TOOLONGVALUE','echo %a39%','epush','var /clear','epop','echo %a39%','var /clear','echo %a39%']
 s=s[:i]+'  for c in '+repr(commands)+':\n'+s[j:]
 s=s[:s.index('  for mode,k in (')]+"  for mode,k in [('base',63)]:\n"+s[s.index('   with TemporaryDirectory(dir=',s.index('  for mode,k in (')):]
exec(compile(s,str(p),'exec'))
