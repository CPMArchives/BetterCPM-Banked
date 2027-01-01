import re
import os,pty,select,time,subprocess,tempfile,sys,hashlib,json
from pathlib import Path
sim,image=map(Path,sys.argv[1:3])
src=image.read_bytes()
entry=os.getenv('ENTRY','1ff8')
rows=map(json.loads,Path('links.jsonl').read_text().splitlines())
row,=[r for r in rows if r['path']=='maintenance/base/cpmsim-63/drivers.img']
assert hashlib.sha256(src).hexdigest()==row['image']
def test(w,point,tail):
 (w/'diskdefs').write_bytes(Path('diskdefs').read_bytes())
 (w/'disks/images').mkdir(parents=True)
 disk=w/'disks/drivea.dsk'
 disk.write_bytes(src)
 for name,data in [('wbig.com',bytes(65536)),('wjob.sub',b'USER 7\r\nWBIG\r\n'+(b'ECHO UNREAD\r\n' if tail else b'')+b'\x1a')]:
  (w/'file').write_bytes(data)
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(disk),'file','0:'+name],cwd=w,check=True)
 master,slave=pty.openpty()
 p=subprocess.Popen([sim],cwd=w,stdin=slave,stdout=slave,stderr=slave,env=dict(os.environ,ENTRY=entry,POINT=point,VECTOR=sys.argv[3]))
 buf=b'';sent=False
 try:
  until=time.time()+15
  while time.time()<until:
   if select.select([master],[],[],.03)[0]:buf+=os.read(master,4096)
   if not sent and re.search(rb'\rA0[^\r\n]*>  \rA0 [^\r\n]*> ',buf):
    (w/'armed').touch();os.write(master,b'submit wjob\r');sent=True
   if b'Bad Sector' in buf and sent==True:
    os.write(master,os.getenv('KEY','A').encode());sent=2
   if (w/'end').exists() and (w/'end').stat().st_size:break
 finally:
  p.kill();p.wait();os.close(master);os.close(slave)
 events=(w/'events').read_text().splitlines() if (w/'events').exists() else []
 assert events and (w/"end").exists(),(events[-20:],buf[-500:],p.returncode)
 files=subprocess.check_output(['cpmls','-f','bettercpm-romwbw',str(disk)],cwd=w)
 print(json.dumps(dict(entry=entry,absent=bool(os.getenv("ABSENT")),repeat=bool(os.getenv("REPEAT")),point=point,vector=sys.argv[3],key=os.getenv('KEY','A'),tail=tail,events=events,end=(w/'end').read_text().strip(),queue=b'$$$.sub' in files.lower(),bad_sector=b'Bad Sector' in buf)),flush=True)
for point in sys.argv[4:]:
 for tail in [True,False]:
  with tempfile.TemporaryDirectory() as d:test(Path(d),point,tail)
