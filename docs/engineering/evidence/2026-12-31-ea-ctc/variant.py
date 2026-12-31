from pathlib import Path
import subprocess,shlex
s=Path('timerobs.c').read_text()
s=s.replace('static unsigned acked, ctc_dispatch;', '''static unsigned acked, ctc_dispatch, curvec,curpc;
static FILE *extra;''').replace('if(!logctc) {','if(!logctc) {extra=fopen("extra","w");')
s=s.replace('   Z80Execute(&cpu_z80);','''   if(cpu_z80.int_req && cpu_z80.IFF1 && !cpu_z80.defer_int){curvec=cpu_z80.int_vector;curpc=pc;}
   Z80Execute(&cpu_z80);''').replace('if(ctcnum==3){acked=1;', '''if(ctcnum==3){fprintf(extra,"%llu %d %u %04x %04x %d\\n",cycles+cpu_z80.tstates,have_im2,curvec,curpc,cpu_z80.PC,live_irq);fflush(extra);acked=1;''')
for n in ['audit','quick']:
 if n=='quick':s=s.replace('ctc_tick(921);','ctc_tick(921);\n                if((ctc_irqmask & 8) && !live_irq) poll_irq_event();')
 Path(n+'.c').write_text(s)
 link=shlex.split(subprocess.check_output(['make','-nB','rc2014'],text=True).splitlines()[-1])
 subprocess.run(['cc','-O3','-c',n+'.c','-o',n+'.o'],check=True)
 link[link.index('rc2014.o')]=n+'.o'
 link[link.index('libz80/libz80.o')]='timercore.o'
 link[-1]=n
 subprocess.run(link,check=True)
