"""Change the live table at validation boundaries in a disposable emulator only."""
from pathlib import Path
import os,sys,time,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import probe
from check_banked_cpx import Terminal,ide_header
src,media,*rom=map(lambda x:Path(x).resolve(),sys.argv[1:])
machine='romwbw' if rom else 'cpmsim'
read,write=('mem_read0','mem_write0') if rom else ('getmem','putmem')
probe.body+=f"""
 static int step,seen;
 if(b0 && pos==0x25e7){{
   FILE *plan=fopen("plan","r");
   step=seen=0;
   if(plan){{step=fgetc(plan)-'0';fclose(plan);}}
 }}
 if(step && b0 && pos==0x360b && ++seen==(step==3?1:2)){{
   if({read}(0x3fcb)!=0xf4 || {read}(0x3fcc)!=0x71 || {read}(0x71f8)!='A') exit(85);
   if(step==1) {write}(0x71f9,'N');
   if(step==2) {write}(0x72f3,1);
   if(step==3) {write}(0x71f4,255);
   FILE *fired=fopen("fired","a");fprintf(fired,"%d",step);fclose(fired);
   step=0;
 }}
"""
with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
 w=Path(tmp)
 sim=probe.build(bool(rom),src,w)
 data=(media/'base'/(machine+'-63')/'drivers.img').read_bytes()
 cmd=[str(sim)]
 if rom:
  (w/'session.ide').write_bytes(ide_header(data)+data)
  cmd+=['-b','-8','-c','-R','-f','-r',str(rom[0]),'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(w/'cycles')
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(data)
 t=Terminal(sim,w,command=cmd)
 prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,300)
  def check(c,needle='',step=0):
   (w/'plan').write_text(str(step))
   i=t.cursor;t.type_command(c);t.expect(prompt,180)
   reply=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
   print(step,c,repr(reply),flush=True)
   assert needle in reply and 'BAD INT' not in reply
  check('var a=Old')
  check('var b=Keep','',1)
  check('echo %A% %B%','Nld Keep')
  check('var c=Rejected','VAR reset.',2)
  check('var c','VAR undefined.')
  check('var a=Again')
  check('echo %A%','VAR reset.',3)
  check('var a','VAR undefined.')
  check('var a=Recovered')
  check('echo %A%','Recovered')
  assert (w/'fired').read_text()=='123'
  print('PASS',machine)
 finally:t.close()
