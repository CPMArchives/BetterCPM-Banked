from pathlib import Path as P
import shutil
d=P('../widebin')
out=P('build')
out.mkdir(exist_ok=True)
shutil.copytree(d/'runtime',out/'runtime',dirs_exist_ok=True)
shutil.copy(d/'ch375.h',out)
target=P('target.h').read_text()
def replace(s,begin,end,rep):
    a=s.index(begin); b=s.index(end,a)
    return s[:a]+rep+s[b:]
p=out/'runtime/cpmsim/srcsim/simio.c'
s=replace(p.read_text(),'static unsigned active,pending','static void mark(',target+'\nvoid point(unsigned pc,unsigned sp,int blocked){observe(pc,sp,blocked);}\n')
p.write_text(s)
p=out/'runtime/z80core/simz80.c'
p.write_text(replace(p.read_text(),'{extern void lab_event','if (int_int)', '{extern void point(unsigned,unsigned,int);point(PC,SP,IFF!=3||int_protection);}\n'))
s=(d/'build-usb.sh').read_text().replace('extern void sample_rc(unsigned,int); sample_rc(ctx->tstates,!ctx->IFF1 || ctx->defer_int);','extern void point(unsigned,unsigned,int); point(ctx->PC,ctx->R1.wr.SP,!ctx->IFF1 || ctx->defer_int);')
s=s.replace('f.write_text(s)\nPY',"""a=s.index('static unsigned active,pending')
b=s.index('static void mark(',a)
s=s[:a]+"""+repr(target+'\nvoid point(unsigned pc,unsigned sp,int blocked){observe(pc,sp,blocked);}\n')+"""+s[b:]
s=s.replace('poll_irq_nonim2();event(total);','poll_irq_nonim2();')
f.write_text(s)
PY""")
(out/'rc.sh').write_text(s)
p=out/'runtime/cpmsim/srcsim/simio.c'
s=p.read_text()
for port,label in enumerate(('cons_in','cond_in')):
    at=s.rindex('static BYTE '+label+'(void)')
    i=s.index('{',at)+1
    s=s[:i]+'\n sampleio('+str(port)+');'+s[i:]
i=s.index('{',s.rindex('static void time_out(BYTE data)'))+1
s=s[:i]+'\n init_log();fprintf(outlog,"timer_write %u\\n",data);'+s[i:]
p.write_text(s)
