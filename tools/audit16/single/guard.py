"""Poison retired scratch on first dispatch and check it at every command return."""
from pathlib import Path
import os,sys,time,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import probe
from check_banked_cpx import Terminal,ide_header
src,media,*rom=map(lambda x:Path(x).resolve(),sys.argv[1:])
machine='romwbw' if rom else 'cpmsim'
read,write=('mem_read0','mem_write0') if rom else ('getmem','putmem')
probe.body+=f"""
 static int primed;
 if(b2 && pos==0x3200){{
   for(unsigned u=0x4c80;u<0x5100;u++){{
     if(u>=0x4d00 && u<0x4eb0)continue;
     unsigned char pattern=(u^(u>>8)^0xa5)&255;
     if(primed && {read}(u)!=pattern) exit(88);
     if(!primed) {write}(u,pattern);
   }}
   primed=1;
   FILE *fired=fopen("fired","a");fputc('.',fired);fclose(fired);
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
  def check(c,needle=''):
   n=(w/'fired').stat().st_size
   i=t.cursor;t.type_command(c);t.expect(prompt,180)
   reply=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
   print(c,repr(reply),flush=True)
   assert needle in reply and 'BAD INT' not in reply and (w/'fired').stat().st_size>n
  check('var b='+'b'*120)
  check('var a='+'a'*120)
  check('var c=12345')
  check('var c=123456','VAR full.')
  check('echo %c%','12345')
  check('epush')
  check('echo %a%%b%','VAR expansion exceeds 127.')
  check('var a=x')
  check('var /d b')
  check('var b=Blue')
  check('alias hi=   echo MiXeD')
  check('hi %a% %b% %c%','MiXeD x Blue 12345')
  check('echo %%','%')
  check('alias echo=hi','VAR invalid.')
  check('var','B=Blue')
  check('epop')
  check('echo %c%','12345')
  check('var b','B='+'b'*120)
  check('var a','A='+'a'*120)
  check('var /d a')
  check('var a=')
  check('echo X%a%Y','XY')
  check('b2stat')
  print('PASS',machine)
 finally:t.close()
