"""Build host-only association observers; does not write guest memory.

Derived from the observer build method in incident PR #148. Requires the
matching emulator sources and a fresh output directory without spaces.
"""
from pathlib import Path
import subprocess as sp, sys, shlex
here=Path('tools/ccp15')
prefix=''
body=r"""
if(b0 && (pos==0x4c18 || pos==0x4903 || pos==0x1c03 || pos==0x1d05 || pos==0x1c06)) {
 unsigned char *bank=MEMORY;
 if(bank[0x4bf3]==1 || bank[0x4bf3]==2) {
  FILE *a=fopen("seen","a");
  fprintf(a,"%04x %02x ",pos,bank[0x4bf3]);
  for(unsigned j=0x1c00;j<0x1e00;j++)fprintf(a,"%02x",bank[j]);
  fprintf(a," ");
  for(unsigned j=0x255d;j<0x2563;j++)fprintf(a,"%02x",bank[j]);
  fprintf(a,"\n");fclose(a);
 }
}
"""
def build(rc,src,w):
 if rc:
  h=(here/'timing/gap.inc').read_text().replace('if (eligible)',"""unsigned b0=map==0x3332,b2=bankreg[0]==54,pos=pc,st=cpu_z80.R1.wr.SP,count=cpu_z80.R1.wr.BC;
  unsigned long long tick=now;
  """+body+'if (eligible)').replace('fprintf(f,"D ',prefix.replace('FILEPTR','f')+'fprintf(f,"D ')
  h=h.replace('if (eligible) {',"""
   static unsigned pp,pm;
   static unsigned long long hist[18],ts;
   static unsigned band;
   hist[band]+=now-ts;ts=now;band=pc>>12;
   if(map==0x3332 && pc>=0x1199 && pc<0x11b5)band=16;
   if(map==0x3332 && pc>=0x818f && pc<0x81ab)band=17;
   if(eligible) {
    if(live && now-prev>=500000) {
      fprintf(f,"L %04x %04x %04x %04x %llu",pm,pp,map,pc,now-prev);
      for(int x=0;x<18;x++)fprintf(f," %llu",hist[x]);
      fprintf(f,"\\n");fflush(f);
    }
    pp=pc;pm=map;
    for(int x=0;x<18;x++)hist[x]=0;
   }
   if (eligible) {""")
  s=(src/'rc2014.c').read_text()
  p='Z80ExecuteTStates(&cpu_z80, tstates);'
  assert s.count(p)==1
  (w/'obs.c').write_text(s.replace(p,h))
  lines=(src/'Makefile').read_text().splitlines()
  index=next(i for i,line in enumerate(lines) if line.startswith('rc2014:'))
  cmd=shlex.split(lines[index+1].strip())
  assert cmd[0]=='cc' and '$' not in ' '.join(cmd)
  sp.run(['cc','-I.','-O2','-c',w/'obs.c','-o',w/'obs.o'],cwd=src,check=True)
  cmd[cmd.index('rc2014.o')]=str(w/'obs.o');cmd[cmd.index('-o')+1]=str(w/'sim')
  sp.run(cmd,cwd=src,check=True)
  return w/'sim'
 h=(here/'cycles.h').read_text().replace('if(!selbnk && PC==0x25e7)',"""unsigned b0=!selbnk,b2=selbnk==2,pos=PC,st=SP,count=256*B+C;
 unsigned long long tick=T;
 """+body+'if(!selbnk && PC==0x25e7)').replace('fprintf(log,',prefix.replace('FILEPTR','log')+'fprintf(log,')
 (w/'cpmsim_stack_trace.h').write_text(h)
 build=w/'build.py'
 build.write_text(Path('tools/build_cpmsim_stack_trace.py').read_text().replace(",'cpmsim/srctools'",''))
 sp.check_output([sys.executable,'-B',build,src,'--output',w/'lab'])
 return w/'lab/cpmsim/cpmsim'

if not __debug__:raise SystemExit('Enable Python assertions')
src,out=map(lambda p:Path(p).resolve(),sys.argv[1:3])
rc=len(sys.argv)>3
out.mkdir(parents=True,exist_ok=False)
body=body.replace('MEMORY','(ramrom+(50<<14))' if rc else 'memory[0]')
print(build(rc,src,out))
