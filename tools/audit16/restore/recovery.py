import re
import os,pty,select,time,subprocess,tempfile,sys,hashlib,json
from pathlib import Path
sim,image=map(Path,sys.argv[1:3])
src=image.read_bytes()
entry=os.getenv('ENTRY','1ff8')
rows=map(json.loads,Path('links.jsonl').read_text().splitlines())
row,=[r for r in rows if r['path']=='maintenance/base/cpmsim-63/drivers.img']
assert hashlib.sha256(src).hexdigest()==row['image']
def test(w,point,tail,vector,owner,variant,second):
 (w/'recover').write_bytes(src[61824+0x2133:61824+0x2133+134])
 (w/'diskdefs').write_bytes(Path('diskdefs').read_bytes())
 (w/'disks/images').mkdir(parents=True)
 disk=w/'disks/drivea.dsk'
 disk.write_bytes(src)
 for name,data in [('wbig.com',bytes(65536)),('wjob.sub',f'USER {owner}\r\nWBIG\r\n'.encode()+(b'ECHO UNREAD\r\n' if tail else b'')+b'\x1a')]:
  (w/'file').write_bytes(data)
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(disk),'file','0:'+name],cwd=w,check=True)
 master,slave=pty.openpty()
 p=subprocess.Popen([sim],cwd=w,stdin=slave,stdout=slave,stderr=slave,env=dict(os.environ,OWNER=str(owner),POINT=point,VECTOR=vector,VARIANT=str(variant),SECOND=second))
 buf=b'';sent=False
 try:
  until=time.time()+15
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
 return dict(owner=owner,variant=variant,second=second,point=point,vector=vector,tail=tail,events=events,end=(w/'end').read_text().strip(),queue=b'$$$.sub' in files.lower())
def execute(args):
 with tempfile.TemporaryDirectory() as d:
  return test(Path(d),*args)
from concurrent.futures import ThreadPoolExecutor
cases=[]
def pair(points,vector='4c03',owner=7,variant=1,second='0'):
 for point in points.split():
  for tail in (True,False):
   cases.append((point,tail,vector,owner,variant,second))

pair('ffff')
paths={True: '4c6b 4c6d 4c6e 4c70 6000 6001 6003 6005 6008 6009 600b 600e 6012 6015 6019 601c 601d 601f 6022 6023 6025 6026 6028 602a 602b 602d 602e 6031 6032 6033 6034 6035 6038 6039 603a 603c 603d 6335 6336 6338 633a 633c 633f 6342 6091 6092 6094 6095 6096 609a 609e 4c73 4c74 192b 192c 192e 4c77 4c79 4c7b 4c7c 4c7e 4c7f 4c80 4c82 4c83', False: '4c6b 4c6d 4c6e 4c70 6000 6001 6003 6005 6008 6009 600b 600e 6012 6015 6019 601c 601d 601f 6022 6023 6025 6026 6028 602a 602b 602d 602e 6031 6032 6033 6034 6035 6038 6039 603a 603c 603d 6335 6336 6338 633a 633c 633f 6342 6091 6092 6094 6095 6096 609a 609e 4c73 4c74 192b 192c 192e 4c77 4c79 4c7b 4c7c 4c82 4c83'}
for vector in ('4c03','4c0f'):
 for tail,pcs in paths.items():
  for pc in pcs.split():
   cases.append((pc,tail,vector,7,1,'0'))
for owner in (0,1,31): pair('633c 633f',owner=owner)
for variant in (2,3,4,5,6): pair('633c',variant=variant)
for second in ('4c8c','4c8e','4c90','4c93','4c94','4c96','4c97','4c99','4c9b','4c9e'): pair('633c',second=second)
with ThreadPoolExecutor(max_workers=4) as pool:
 for record in pool.map(execute,cases):
  print(json.dumps(record),flush=True)
