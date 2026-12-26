"""Passive emulator sampling. Track deepest SP at interruptible instruction boundaries."""
from pathlib import Path as P
import shutil
out=P('build')
out.mkdir(exist_ok=True)
shutil.copytree('../mmscompareirq/build/runtime',out/'runtime',dirs_exist_ok=True)
shutil.copy('../mmsirqdirect/build/ch375.h',out)
probe=r"""
{
 static unsigned lowest[3]={65536,65536,65536};
 unsigned st=STACK;
 unsigned k=(st>=VAL-64 && st<=VAL)?0:(st>=TOP-80 && st<=TOP)?1:2;
 if (k<2 && st<lowest[k]) {
  static FILE *logdepth;
  if(!logdepth){logdepth=fopen("depth","w");setbuf(logdepth,NULL);}
  fprintf(logdepth,"%u %u %04x %04x\n",k,(k?TOP:VAL)-st,st,IP);
  lowest[k]=st;
 }
}
"""
p=out/'runtime/z80core/simz80.c'
s="#include <stdio.h>\n"+p.read_text()
key="        if (int_int) {"
assert s.count(key)==1
p.write_text(s.replace(key,'if (int_mode==2 && IFF==3 && !int_protection)'+probe.replace('VAL','0x2113').replace('TOP','0xfd80').replace('STACK','SP').replace('IP','PC')+key))
s=P('../mmsirqdirect/build/rc.sh').read_text()
block='if(cpu_z80.M1 && cpu_z80.IM==2 && cpu_z80.IFF1 && !cpu_z80.defer_int && !(addr>=0xfdc3 && addr<=0xfdd8) && bankreg[0]==64)'+probe.replace('VAL','0x2104').replace('TOP','0xfd78').replace('STACK','cpu_z80.R1.wr.SP').replace('IP','addr')
s=s.replace("ac=root/'acia.c'",'''key="if(cpu_z80.M1 && bankreg[0]==50"
assert s.count(key)==1
s=s.replace(key,'''+repr(block)+'''+key)
ac=root/'acia.c' ''')
(out/'rc.sh').write_text(s)
