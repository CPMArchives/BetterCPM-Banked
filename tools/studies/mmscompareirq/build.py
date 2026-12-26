from pathlib import Path as P
import shutil
d=P('../widebin')
out=P('build')
out.mkdir(exist_ok=True)
shutil.copytree(d/'runtime',out/'runtime',dirs_exist_ok=True)
shutil.copy(d/'ch375.h',out)
target=P('stim.c').read_text()
p=out/'runtime/cpmsim/srcsim/simio.c'
s=p.read_text()
s=s[:s.index('static unsigned active,pending')]+target.replace('static void event(', 'void lab_event(')+s[s.index('static void mark('):]
p.write_text(s)
s=(d/'build-usb.sh').read_text().replace('extern void sample_rc(unsigned,int); sample_rc(ctx->tstates,!ctx->IFF1 || ctx->defer_int);','')
s=s.replace('f.write_text(s)\nPY',"""a=s.index('static unsigned active,pending')
b=s.index('static void mark(',a)
s=s[:a]+"""+repr(target)+"""+s[b:]
ac=root/'acia.c'
x=ac.read_text().replace('acia->status |= 0x01;', 'acia->status |= 0x01;extern void arrival(unsigned,unsigned);arrival(acia->rxchar,acia->status&32);').replace('acia->status &= ~0x21;', 'extern void removal(unsigned);removal(acia->rxchar);acia->status &= ~0x21;')
ac.write_text(x)
f.write_text(s)
PY""")
(out/'rc.sh').write_text(s)
