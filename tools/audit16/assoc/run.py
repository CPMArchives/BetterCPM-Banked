import os,sys,json,hashlib,subprocess,tempfile,time,re
from pathlib import Path
from check_banked_cpx import Terminal,ide_header,DISKDEFS
from check_banked_calls import assemble

here=Path(__file__).resolve().parent
src,root,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
rom=os.getenv('ROM')
platform='romwbw' if rom else 'cpmsim'
out.mkdir(exist_ok=True,parents=True)
def run(sim,w,key,mode,size):
 disk=(root/key/'drivers.img').read_bytes()
 (w/'disk').write_bytes(disk)
 (w/'diskdefs').write_text(DISKDEFS)
 (w/'note').write_bytes(b'HELLO\r\n')
 source=(here/'line.mac').read_text()
 if os.getenv('WARM'):source=source.replace('        RET\nFAIL:', '        JP 0\nFAIL:')
 assemble(w,'z80asm','line',source,256)
 for f,n in [('line.bin','0:ln.com'),('note','7:note.sub'),('note','7:note.txt'),('note','4:note.txt')]:
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',f,n],cwd=w,check=True)
 data=(w/'disk').read_bytes()
 cmd=[str(sim)]
 if rom:
  (w/'session.ide').write_bytes(ide_header(data)+data)
  cmd+=['-b','-8','-c','-R','-f','-r',rom,'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(w/'counter.log')
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(data)
 t=Terminal(sim,w,command=cmd)
 prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
 result=dict(exit='JP 0' if os.getenv('WARM') else 'RET',profile=key,mode=mode,size=size,sha256=hashlib.sha256(disk).hexdigest())
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,120)
  if mode!='direct':
   t.type_command('config /assoc '+('sub' if mode=='s' else 'txt')+' '+mode+' ln')
   t.expect('Association saved',40);t.expect(prompt,40)
  t.type_command('a4:');t.expect(prompt,40)
  t.type_command('a0:ln' if mode=='direct' else ('a7:note.sub' if mode=='s' else 'a7:note.txt'))
  t.expect('LINE>',35)
  for i in range(size):
   os.write(t.master,b'x');t.expect('x',5)
  if size<255:os.write(t.master,b'\r')
  t.expect('COUNT=%02X'%size,10)
  result['count']=size
  result['file']=t.expect('FILE (OK|BAD)',6)
  result['return']=t.expect(prompt,9)
  t.type_command('ver');result['next']=t.expect(prompt,9)
 except Exception as exc:result['error']=type(exc).__name__
 finally:
  t.close()
  result['tail']=bytes(t.data[-200:]).decode('latin1')
  if (w/'seen').exists():result['trace']=(w/'seen').read_text().splitlines()[-14:]
  print(json.dumps(result),flush=True)
with tempfile.TemporaryDirectory(dir='/tmp') as temp:
 sim=src
 for arg in sys.argv[4:]:
  profile,mode,size=arg.split(':')
  with tempfile.TemporaryDirectory(dir='/tmp') as td:run(sim,Path(td),profile+'/'+platform,mode,int(size))
