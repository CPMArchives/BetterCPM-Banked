"""Build in an already compiled private USB emulator source directory."""
from pathlib import Path
import shlex,subprocess
s=Path('rc2014.c').read_text()
def patch(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
patch('static void ctc_interrupt(struct z80_ctc *c)',"""static FILE *logctc;
static unsigned long long cycles;
static unsigned acked, ctc_dispatch;
static void ctc_interrupt(struct z80_ctc *c)""")
patch('if (!(ctc_irqmask & (1 << i))) {',r'''if(i==3) fprintf(logctc,"R %llu %u %u\n",cycles,!!(ctc_irqmask&8),ctc_dispatch);
        if (!(ctc_irqmask & (1 << i))) {''')
patch('ctc_irqmask &= ~(1 << ctcnum);',r'''ctc_irqmask &= ~(1 << ctcnum);
        if(ctcnum==3){acked=1;fprintf(logctc,"A %llu\n",cycles+cpu_z80.tstates);}''')
patch('static void ctc_write(uint8_t channel, uint8_t val)\n{',r'''static void ctc_write(uint8_t channel, uint8_t val)
{
    if(channel>=2)fprintf(logctc,"W %llu %u %u\n",cycles+cpu_z80.tstates,channel,val);
    if(channel==3 && val==3)fflush(logctc);''')
patch('Z80ExecuteTStates(&cpu_z80, tstates);',Path(__file__).with_name('observe.inc').read_text())
Path('timerobs.c').write_text(s)
link=shlex.split(subprocess.check_output(['make','-nB','rc2014'],text=True).splitlines()[-1])
for obj,src in [('timerobs.o','timerobs.c'),('timercore.o','libz80/z80.c')]:
    subprocess.run(['cc','-O3','-c',src,'-o',obj],check=True)
link[link.index('rc2014.o')]='timerobs.o'
link[link.index('libz80/libz80.o')]='timercore.o'
link[-1]='timerobs'
subprocess.run(link,check=True)
