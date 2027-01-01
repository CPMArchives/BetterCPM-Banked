"""Build disposable observers. Run from repository root with PYTHONPATH=tools."""
from pathlib import Path
import subprocess as sp,sys,os,json,shutil,time
from tempfile import TemporaryDirectory
from check_banked_cpx import Terminal,ide_header
here=Path('tools/ccp15')
body="""
static unsigned readbytes,writebytes,reads,writes,loopmax,editmax,hostmax,hostv,privatev,prev_copy;
static unsigned long long prev_tick,copy_ticks;
if(b2 && pos>=0x3200 && pos<0x5200){
 if(st>0x2e50 && st<=0x2eb0 && 0x2eb0-st>loopmax)loopmax=0x2eb0-st;
 if(st>=0x2e00 && st<0x2e50 && 0x2e50-st>editmax)editmax=0x2e50-st;
}
if(b0 && pos==0x360b)hostv++;
if(b2 && pos==0x4000)privatev++;
if(b0 && pos>=0x1e00 && pos<0x4000 && st>=0x7000 && st<=0x70b0 && 0x70b0-st>hostmax)hostmax=0x70b0-st;
if(b0 && pos==0x25e7)readbytes=writebytes=reads=writes=prev_copy=copy_ticks=0;
if(prev_copy)copy_ticks+=tick-prev_tick;
prev_copy=(b2 && pos>=0x5100 && pos<0x5200) || ((b0||b2) && pos>=0x3920 && pos<0x3990);
prev_tick=tick;
if(b2 && pos==0x5108){readbytes+=count;reads++;}
if(b2 && pos==0x5145){writebytes+=count;writes++;}
"""
prefix='fprintf(FILEPTR,"M %u %u %u %u %u %u %u %u %u %llu ",readbytes,writebytes,reads,writes,loopmax,editmax,hostmax,hostv,privatev,copy_ticks);'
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
  cmd=sp.check_output(['make','-nB','rc2014'],cwd=src,text=True).splitlines()[-1].split()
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
def run(sim,rom,image,w):
 counter=w/'counter.log'
 data=image.read_bytes()
 if rom:
  (w/'session.ide').write_bytes(ide_header(data)+data)
  cmd=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom),'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(counter)
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(data)
  cmd=[str(sim)]
 t=Terminal(sim,w,command=cmd)
 prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,180)
  for c in ['rem test','echo latency','var a=One','echo %A%','var a=Two','echo %A%','var b='+'v'*70,'dir /ver','dir /ver','big','dir /ver','dir /ver','push','pop','epush','epop','echo done','b2stat','b2stat']:
   n=len(counter.read_text().splitlines()) if counter.exists() else 0
   i=t.cursor;t.type_command(c);t.expect(prompt,90)
   lines=counter.read_text().splitlines()[n:]
   r=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].split('\r')[0]
   print(json.dumps([str(image.parent.relative_to(image.parents[2])),c,r,lines]),flush=True)
   assert len([x for x in lines if x.startswith('M ')])==1
 finally:t.close()
if __name__=='__main__':
 src,media,*rom=map(lambda p:Path(p).resolve(),sys.argv[1:])
 name='romwbw' if rom else 'cpmsim'
 with TemporaryDirectory(dir='/tmp') as tmp:
  sim=build(bool(rom),src,Path(tmp))
  for mode,k in ([('base',63),('base',62)] if os.getenv('FOCUS') else [('base',63),('plain',63),('tc',63),('base',62)]):
   with TemporaryDirectory(dir='/tmp') as d:
    run(sim,rom[0] if rom else None,media/mode/f'{name}-{k}/drivers.img',Path(d))
