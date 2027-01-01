import re
import os,pty,select,time,subprocess,tempfile,sys,hashlib,json
from pathlib import Path
sim,image=map(Path,sys.argv[1:3])
src=image.read_bytes()
entry=os.getenv('ENTRY','1ff8')
rows=map(json.loads,Path('links.jsonl').read_text().splitlines())
row,=[r for r in rows if r['path']=='maintenance/base/cpmsim-63/drivers.img']
assert hashlib.sha256(src).hexdigest()==row['image']
def test(w,point,tail,vector,owner,variant,alt):
 (w/'seed').write_bytes(src[61824+0x38d:61824+0x38d+318])
 (w/'diskdefs').write_bytes(Path('diskdefs').read_bytes())
 (w/'disks/images').mkdir(parents=True)
 disk=w/'disks/drivea.dsk'
 disk.write_bytes(src)
 for name,data in [('wbig.com',bytes(65536)),('wjob.sub',f'USER {owner}\r\nWBIG\r\n'.encode()+(b'ECHO UNREAD\r\n' if tail else b'')+b'\x1a')]:
  (w/'file').write_bytes(data)
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(disk),'file','0:'+name],cwd=w,check=True)
 master,slave=pty.openpty()
 p=subprocess.Popen([sim],cwd=w,stdin=slave,stdout=slave,stderr=slave,env=dict(os.environ,OWNER=str(owner),POINT=point,VECTOR=vector,MODE=str(variant),ALT=str(alt)))
 buf=b'';sent=False
 try:
  until=time.time()+45
  while time.time()<until:
   if select.select([master],[],[],.03)[0]:buf+=os.read(master,4096)
   if not sent and re.search(rb'\rA0[^\r\n]*>  \rA0 [^\r\n]*> ',buf):
    (w/'armed').touch();os.write(master,b'submit wjob\r');sent=True
   if b'Bad Sector' in buf and sent is True:
    os.write(master,os.getenv('KEY','A').encode());sent=2
   if (w/'end').exists() and (w/'end').stat().st_size:break
 finally:
  p.kill();p.wait();os.close(master);os.close(slave)
 events=(w/'events').read_text().splitlines() if (w/'events').exists() else []
 assert events and (w/"end").exists(),(events[-20:],buf[-500:],p.returncode)
 files=subprocess.check_output(['cpmls','-f','bettercpm-romwbw',str(disk)],cwd=w)
 return dict(owner=owner,variant=variant,alt=alt,point=point,vector=vector,tail=tail,events=events,end=(w/'end').read_text().strip(),queue=b'$$$.sub' in files.lower())
def execute(args):
 with tempfile.TemporaryDirectory() as d:
  return test(Path(d),*args)
from concurrent.futures import ThreadPoolExecutor
if __name__=='__main__':
 cases=[]
 def pair(point,vector,variant,alt=6,owner=7):
  for tail in (True,False):
   cases.append((point,tail,vector,owner,variant,alt))
 if sys.argv[3:]==['exhaustive']:
  record=execute(('0',True,'0',7,0,0))
  assert record['end']=='verified'
  print(json.dumps(record['events']))
  sys.exit(0)
 routes=[('4c67','0'),('4c67','4c0f'),('633c','4c03')]
 for point,vector in routes:
  for mode in (1,3,4):pair(point,vector,mode)
  for alt in range(32):
   if alt!=7:pair(point,vector,2,alt)
  for bit in range(8):pair(point,vector,5,1<<bit)
 for owner in range(32):
  if owner!=7:pair('633c','4c0f',1,0,owner)
 for vector in ('4c03','4c0f'):
  for value in (0x87,0xe7,0x07,0x10,0x13,0x47,0,0xc0):
   pair('633c',vector,6,value)
  for step in (1,2,3):pair('5832',vector,7,step)
 for point in ('4c78','4c7b','4c90'):
  pair(point,'0',2)
  pair(point,'4c0f',2)
 with ThreadPoolExecutor(max_workers=4) as pool:
  for record in pool.map(execute,cases):
   print(json.dumps(record),flush=True)
