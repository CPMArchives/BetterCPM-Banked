"""Reuse the project's CTC accounting, with diagnostic output on failed invariants."""
from pathlib import Path
import subprocess,sys,shlex
src,w=map(lambda x:Path(x).resolve(),sys.argv[1:3])
w.mkdir(exist_ok=True)
s=(src/'rc2014.c').read_text()
def patch(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b)
patch('static void ctc_interrupt(struct z80_ctc *c)',"""static FILE *logctc;
static unsigned long long cycles;
static unsigned acked,ctc_dispatch;
static void ctc_interrupt(struct z80_ctc *c)""")
patch('if (!(ctc_irqmask & (1 << i))) {',r'''if(i==3)fprintf(logctc,"R %llu %u %u\n",cycles,!!(ctc_irqmask&8),ctc_dispatch);
 if (!(ctc_irqmask & (1 << i))) {''')
patch('ctc_irqmask &= ~(1 << ctcnum);',r'''ctc_irqmask &= ~(1 << ctcnum);
 if(ctcnum==3){acked=1;fprintf(logctc,"A %llu\n",cycles+cpu_z80.tstates);}''')
patch('static void ctc_write(uint8_t channel, uint8_t val)\n{',r'''static void ctc_write(uint8_t channel, uint8_t val)
{
 if(channel>=2)fprintf(logctc,"W %llu %u %u\n",cycles+cpu_z80.tstates,channel,val);
 if(channel==3 && val==3)fflush(logctc);''')
obs=Path('tools/ccp15/ctc/observe.inc').read_text()
start=obs.index('   if(enter){')
obs=obs[:start]+obs[start:].replace('abort();',r'''{fprintf(logctc,"FAIL line %d pc %04x map %04x im %u sp %04x saved %04x lastPC %04x vector %u\n",__LINE__,cpu_z80.PC,map,cpu_z80.IM,cpu_z80.R1.wr.SP,sp0,pc0,cpu_z80.int_vector);fflush(logctc);exit(92);}''')
obs=obs.replace('if(cpu_z80.PC!=isr','if(isr!=0xa010 || cpu_z80.PC!=isr').replace('after!=((before+1)&255)','after!=before || pc!=0xa011')
patch('Z80ExecuteTStates(&cpu_z80, tstates);',obs)
if '--quick' in sys.argv:
 patch('ctc_tick(921);','ctc_tick(921);\n                if((ctc_irqmask & 8) && !live_irq) poll_irq_event();')
(w/'main.c').write_text(s)
link=shlex.split(subprocess.check_output(['make','-nB','rc2014'],cwd=src,text=True).splitlines()[-1])
for obj,path in [('rc2014.o',w/'main.c'),('libz80/libz80.o',src/'libz80/z80.c')]:
 dest=w/Path(obj).name
 subprocess.run(['cc','-I.','-O3','-c',path,'-o',dest],cwd=src,check=True)
 link[link.index(obj)]=str(dest)
link[-1]=str(w/'timer')
subprocess.run(link,cwd=src,check=True)
