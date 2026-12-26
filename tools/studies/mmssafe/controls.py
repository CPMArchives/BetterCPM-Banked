"""Boot unmodified system regions on private media. Run from input directory."""
import os,time,sys,tempfile,hashlib
from pathlib import Path as P
from test_romwbw_system import Terminal
def sha(a):return hashlib.sha256(a).hexdigest()
name=sys.argv[1]
rc=name.startswith('rc')
std=name.endswith('std')
a=bytearray(P(name+('.img' if rc else '.dsk')).read_bytes())
d=P('detect.bin').read_bytes()
assert len(d)<=384
print(name,'original',sha(a),'client',sha(d))
with tempfile.TemporaryDirectory() as tmp:
 w=P(tmp)
 if rc:
  off=131072
  num=512
  entries=[i for i in range(off,off+num*32,32) if a[i]!=229]
  used={int.from_bytes(a[i+j:i+j+2],'little') for i in entries for j in range(16,32,2)}
  block=next(b for b in range(10,2000) if b not in used)
  k=next(i for i in range(off,off+num*32,32) if a[i]==229)
  a[k:k+32]=b'\0DETECT  COM\0\0\0\3'+block.to_bytes(2,'little')+bytes(14)
  i=off+4096*block
  a[i:i+384]=d.ljust(384,b'\0')
  with (w/'test.ide').open('wb') as disk, (P(os.environ['LAB'])/'Banked-USB.ide').open('rb') as template:
   h=bytearray(template.read(1024))
   if std:
    for word,value in [(1,260),(54,260),(8,16640),(57,16640),(60,16640),(58,0),(61,0)]:
     h[512+2*word:514+2*word]=value.to_bytes(2,"little")
   disk.write(h);disk.write(a)
   if not std:disk.truncate(136315904)
  sim=P(os.environ['RCSIM'])
  cmd=[str(sim),'-b','-a','-f','-r',os.environ['LAB']+'/RCZ80_std.rom','-i','test.ide']
  if std and not os.getenv('FORCE_RC'):
   sim=P('native/romwbw_emu/src/romwbw_emu').resolve()
   (w/'system.img').write_bytes(a)
   cmd=[str(sim),'--romwbw='+str(P('emu.rom').resolve()),'--disk0=system.img','--boot=2','--no-config','--strict-io','--max-instructions=2000000000']
  command='DETECT'
 else:
  (w/'disks').mkdir()
  (w/'disks/drivea.dsk').write_bytes(a)
  b=bytearray([229])*256256
  b[6656:6688]=b'\0DETECT  COM\0\0\0\3\2'+bytes(15)
  for j in range(3):
   i=6656+128*[19,25,5][j]
   b[i:i+128]=d[j*128:j*128+128].ljust(128,b'\0')
  if std:
   b=bytearray([229])*368640
   b[27648:27680]=bytes(1)+b'DETECT  COM'+bytes([0,0,0,3,1])+bytes(15)
   b[31232:31488]=d[:256]
   b[27904:28032]=d[256:].ljust(128,bytes(1))
  (w/'disks/driveb.dsk').write_bytes(b)
  sim=P(os.environ['STSIM' if std else 'STOCKSIM'])
  cmd=[str(sim),'-z','-d',str(w/'disks')]
  command='B:DETECT'
 print('sim',sha(sim.read_bytes()))
 t=Terminal(sim,w,command=cmd)
 try:
  if rc and '-b' in cmd:
   t.expect('Boot .*Help.*:',12); time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
  t.expect('A[0]?>',42)
  for _ in range(2):
   time.sleep(1)
   for c in (command+"\r").encode():
    os.write(t.master,bytes([c]));time.sleep(.095)
   t.expect('DISC skipped',12)
   t.expect('A[0]?>',6)
  assert t.data.count(b'DISC ')==2
  print('PASS',name)
 finally:
  t.close()
  print(bytes(t.data[-700:]))
