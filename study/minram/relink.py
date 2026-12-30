"""Run in the lab. Build private 1.4 source variants for the regression suite."""
from pathlib import Path
import shutil,os,sys,tempfile,struct
from pools import bounded
root=Path(__file__).resolve().parents[2]
lab=Path.cwd()
out=lab/'repair'
out.mkdir()
for d in ['tools','src','sdk','metadata']:
 shutil.copytree(root/d,out/d)
for rc in [False,True]:
 p=out/'src/banked/mms'/('rc' if rc else '')/'resident.mac'
 p.write_text(bounded(rc)('resident',p.read_text()))
sys.path.insert(0,str(out/'tools'))
from banked_mms import system_commands
for rc in [False,True]:
 image='rc-MMS.ide' if rc else 'mms/drivea.dsk'
 data=bytearray(((lab if rc else Path(os.environ['CP']))/image).read_bytes())
 base=131072+1024*rc
 with tempfile.TemporaryDirectory() as tmp:
  for name,content in system_commands(Path(tmp),rc=rc).items():
   tag=b'\0'+name.split('.')[0].upper().ljust(8).encode()+b'COM'
   i=next(i for i in range(base,base+16384,32) if data[i:i+12]==tag)
   assert data[i+15]==(len(content)+127)//128
   for j in range(0,len(content),4096):
    pos=base+4096*struct.unpack_from('<H',data,i+16+j//2048)[0]
    part=content[j:j+4096]
    data[pos:pos+len(part)]=part
 (out/image).parent.mkdir(exist_ok=True)
 (out/image).write_bytes(data)
for name in ['rom','bin']:(out/name).symlink_to(lab/name)
(out/'logs').mkdir()
