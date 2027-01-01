from check_banked_cpx import DISKDEFS,Terminal,ide_header
import json,os,subprocess,sys,time,tempfile,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
if not __debug__:raise SystemExit('Assertions required')
sim,root=map(Path,sys.argv[1:3])
links={r['path']:r['image'] for r in map(json.loads,(root/'links.jsonl').read_text().splitlines())}
prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
def run(key):
 with tempfile.TemporaryDirectory() as d:
  w=Path(d)
  src=(root/key).read_bytes()
  (w/"bank").write_bytes(src[32640:32640+65536])
  assert hashlib.sha256(src).hexdigest()==links[key]
  disk=w/'disk'
  disk.write_bytes(src)
  (w/'diskdefs').write_text(DISKDEFS)
  def put(name,data):
   (w/'file').write_bytes(data)
   subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','file','0:'+name],cwd=w,check=True)
  put('xcold.com',bytes.fromhex('2a01002b2b2be9'))
  put('xpass.com',bytes.fromhex('1109010e09cd0500c9')+b'NEXT PROGRAM OK$')
  put('xjob.sub',b'XPASS\r\nECHO TAILOK\r\n\x1a')
  queued=bool(os.getenv('QUEUED'))
  if queued:
   put('xtrip.sub',b'XCOLD\r\nXBAD\r\n\x1a')
   put('xbad.com',bytes.fromhex('1109010e09cd0500c9')+b'UNREAD EXECUTED$')
  rc='romwbw' in key
  if rc:
   (w/'session.ide').write_bytes(ide_header(disk.read_bytes())+disk.read_bytes())
   cmd=[str(sim),'-b','-8','-c','-R','-f','-r',os.environ['ROM'],'-i','session.ide']
  else:
   (w/'disks/images').mkdir(parents=True)
   disk.rename(w/'disks/drivea.dsk')
   cmd=[str(sim)]
  t=Terminal(sim,w,command=cmd)
  result=dict(path=key,image=links[key],boots=0,jobs=0)
  try:
   if rc:
    t.expect(r'Boot \[H=Help\]:',180)
    time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
   for i in range(int(os.getenv('CYCLES',2))+1):
    t.expect(r'Boot drive: A:',300 if rc else 50)
    t.expect(prompt,300 if rc else 50)
    if queued and i:
     disk.write_bytes(((w/'session.ide') if rc else (w/'disks/drivea.dsk')).read_bytes()[-len(src):])
     files=subprocess.check_output(['cpmls','-f','bettercpm-romwbw','disk'],cwd=w).lower().split()
     assert b'xbad.com' in files
     result.setdefault('queue_on_return',[]).append(b'$$$.sub' in files)
    result['boots']+=1
    t.type_command('submit xjob')
    t.expect('NEXT PROGRAM OK',90 if rc else 40)
    t.expect('TAILOK',90 if rc else 40)
    t.expect(prompt,90 if rc else 40)
    result['jobs']+=1
    if i<int(os.getenv('CYCLES',2)):t.type_command('submit xtrip' if queued else 'xcold')
   if queued:
    assert b'UNREAD EXECUTED' not in t.data and b'XBAD' not in t.data.upper()
    result['queued']=True
  except Exception as exc:
   result['error']=str(exc)[:100];result['last']=t.data[-420:].decode('latin1')
  finally:t.close()
  if queued:
   disk.write_bytes(((w/'session.ide') if rc else (w/'disks/drivea.dsk')).read_bytes()[-len(src):])
   names=subprocess.check_output(['cpmls','-f','bettercpm-romwbw','disk'],cwd=w).lower().split()
   assert b'xbad.com' in names
   result['queue_left']=b'$$$.sub' in names
  if (w/'events').exists():result['events']=(w/'events').read_text().splitlines()
  return result
with ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(run,sys.argv[3:]):print(json.dumps(r),flush=True)
