"""Add disposable test guests to source-built MMS disks. Clean cases are exact copies."""
from pathlib import Path
import hashlib, struct
from check_banked_calls import assemble
from banked_mms import module, system_commands
from mms_rc_image import interruption

root=Path(__file__).resolve().parents[1]
src=root/'src/banked/mms'


def build(w, factory, rom=None, *, mode='clean'):
 rc=rom is not None
 clean=mode in ('clean','mmsclean','fallback')
 if rc:
  assert hashlib.sha256(rom.read_bytes()).hexdigest()=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
 a=bytearray(factory.read_bytes())
 free=244992 if rc else 122240
 expected_image=None
 def asm(name,addr,**values):
  return module(w,name,addr,**values)
 off=0x24400 if rc else 0x24000
 directory=off-0x4000
 used={int.from_bytes(a[i+k:i+k+2],'little') for i in range(directory,off,32) if a[i]!=229 for k in range(16,32,2)}
 blocks=[]
 def put(name,content):
  assert len(name)==11 and not any(a[i:i+12]==b'\0'+name for i in range(directory,off,32))
  for ext,start in enumerate(range(0,len(content),32768)):
   row=next(i for i in range(directory,off,32) if a[i]==229)
   chunk=content[start:start+32768]
   count=(len(chunk)+127)//128
   a[row:row+32]=bytes(32)
   a[row+1:row+12]=name
   a[row+12]=ext*2+(count>128)
   a[row+15]=(count-1)%128+1
   for k in range(0,len(chunk),4096):
    number=next(i for i in range(8,2000) if i not in used)
    used.add(number)
    if name==b'FDFTEST IMG':blocks.append(number)
    struct.pack_into('<H',a,row+16+2*(k//4096),number)
    pos=directory+4096*number
    a[pos:pos+4096]=chunk[k:k+4096].ljust(4096,bytes(1))

 assert all(a[i:i+12] != b'\0MMSFREE COM' for i in range(directory,off,32))
 if not clean:
  put(b'MMSFREE COM',asm('free',256)[0])
  put(b'SPAN    COM',asm('span',256)[0].ljust(64512,b'Z'))

 active=rc and mode.startswith('mms')
 if mode in ('extensions','mmsextensions'):
  import subprocess, sys
  from check_banked_profile_apps import PROBE
  sdk=root/'sdk/banked'
  subprocess.run(['z80asm','-fb','-ocounter.bin',sdk/'counter.mac'],cwd=w,check=True)
  subprocess.run([sys.executable,'-B',sdk/'leaf.py','pack','COUNTER','TICK',
                  'counter.bin','counter.rsx','--fixup','1'],cwd=w,check=True)
  put(b'COUNTER RSX',(w/'counter.rsx').read_bytes())
  put(b'TICKTESTCOM',assemble(w,'z80asm','ticktest',(sdk/'client.mac').read_text(),256)[0])
  put(b'PROBE   COM',assemble(w,'z80asm','probe',PROBE,256)[0])
 boot_test=mode in ('coldboot','nostart','mmscoldboot','mmsnostart')
 no_start=mode in ('nostart','mmsnostart')
 if no_start:
  # Remove the script from this copy to prove startup independence.
  pos=a.index(b'\0STARTUP SUB',directory,off)
  a[pos]=229
 fdf=mode!='limited' and not clean and not boot_test and (not rc or (active and mode=='mms'))
 if fdf:
  from mms_fdf_probe import install
  expected_image=install(root,w,rc,a,put,directory)
 def entry(name):
  return next(i for i in range(directory,off,32) if a[i:i+12]==b'\0'+name)

 # Verify shipped system commands independently of directory placement.
 fault=mode in ('mmsearly','mmsmarked','mmsloaded','mmsretired','mmsopen','mmsreplay')
 for filename,data in system_commands(w,rc=rc).items():
  stem,ext=filename.upper().split('.')
  name=(stem.ljust(8)+ext).encode()
  row=entry(name)
  actual=b''.join(a[directory+4096*k:directory+4096*(k+1)]
                  for k in struct.unpack_from('<8H',a,row+16) if k)
  assert actual[:len(data)]==data and a[row+15]==(len(data)+127)//128
 if fault:
  for filename,data in system_commands(w,rc=True,transform=interruption(mode)).items():
   name=filename.split('.')[0].upper().ljust(8).encode()+b'COM'
   a[entry(name)]=229
   put(name,data)
 if rc and not clean:
  if mode and not active:put(b'MDTRIAL COM',asm('mdtrial',256)[0])
  put(b'MDPROBE COM',asm('mdprobe',256)[0])
 if not clean and (not rc or active):
  _,r=module(w,'resident',924,rc=rc)
  sweep=(src/'rc/sweep.mac').read_text()
  if not rc:
   sweep=sweep.replace('LD DE,3\n','LD DE,1\n').replace('LD DE,0BC00H','LD DE,0DC80H')
  else:
   put(b'RESTART COM',module(w,'restart',256,rc=True)[0])
  def guest(name,data):
   put(name.upper().ljust(8).encode()+b'COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
  guest('sweep',assemble(w,'z80asm','sweep',sweep,0xc000)[0])
  from mms_fdf_probe import pressure
  pressure(root,w,put,r,rc=rc)
  values={k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()}
  values.update(dict(PORT=120,APP=52,META=49) if rc else dict(PORT=21,APP=1,META=15))
  for n in ('blocks','limits','abandon','leak','high','lifetime'):
   guest(n,asm(n,0xc000,**(values if n in ('high','lifetime') else {}))[0])
 assert a[:directory]==factory.read_bytes()[:directory]
 if clean:assert a==factory.read_bytes()
 if mode=='limited':
  assert not rc and a[12]==16
  a[12]=12
 if not rc:(w/'disks/images').mkdir(parents=True)
 with (w/('test.ide' if rc else 'disks/drivea.dsk')).open('xb') as output:output.write(a)
 return free,active,blocks,directory,expected_image
