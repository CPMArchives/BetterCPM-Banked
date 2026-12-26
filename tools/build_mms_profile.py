"""Link a disposable MMS system profile onto a verified 1.1 63 KiB build.

No output is written to the source media. RC requires the pinned ROM and
explicit mms mode. The clean profile omits all test and fault injection guests.
"""
from pathlib import Path
import hashlib, re, struct
from check_banked_calls import assemble

root=Path(__file__).resolve().parents[1]
src=root/'src/banked/mms'


def build(w, factory, rom=None, *, mode='clean'):
 if not __debug__:
  raise RuntimeError('Profile checks require Python assertions')
 rc=rom is not None
 clean=mode in ('clean','mmsclean')
 if rc and mode=='clean':
  raise ValueError('RC requires explicit mmsclean for the opt-in profile')
 free=None
 expected_image=None
 def asm(name,addr,**values):
  text=''.join(f'{key} EQU {value}\n' for key,value in values.items())+(src/(name+'.mac')).read_text()
  data,sym=assemble(w,'z80asm',name,text,addr)
  for val,label in re.findall(r'^([a-f0-9]{4}) .{27}(\w+):',(w/(name+'.lst')).read_text(),re.M):
   sym[label]=int(val,16)
  return data,sym
 a=bytearray(factory.read_bytes())
 assert hashlib.sha256(a).hexdigest()==('b432da306c56dd50de4365fa2ec1c3f1153b7871361f98a63fa64eb205957436' if rc else '1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44')
 def early():
  # The on-disk CCP stays unchanged. The hook runs after verification.
  base=1024 if rc else 0
  assert a[base+0xf200:base+0xf205]==bytes.fromhex('cdfc1e3819')
  assert a[base+0xf27c:base+0xf282]==bytes.fromhex('3a9518cb47c0')
  assert a[base+0xf2ae:base+0xf2b0]==bytes.fromhex('f73c')
  entry=base+0x7f80+0x4c6d
  assert a[entry:entry+3]==bytes.fromhex('c3001e')
  hook=base+0x7f80+0x12d8
  assert a[hook:hook+40]==bytes(40)
  data,_=asm('early',0x12d8,RC=int(rc))
  assert len(data)<=40
  a[hook:hook+len(data)]=data
  a[entry:entry+3]=bytes.fromhex('c3d812')
 if rc:
  assert hashlib.sha256(rom.read_bytes()).hexdigest()=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
 else:
  a[12]=12 if mode=='limited' else 16
  m,_=asm('fixed',0x5600)
  code,g=asm('overlay',0xff65)
  raw,r=asm('resident',924)
  prep,_=asm('prep',5560)
  irq=raw[0x1e07-924:r['IRQLIMIT']-924]
  tail=raw[8192-924:-1]
  body=raw[:100]+bytes(163)+raw[263:r['TEMPLATE']-924]+code
  assert len(code)==106 and len(irq)==217 and len(body)<=5560-924 and len(prep)<=72
  body=(body.ljust(5560-924,b'\0')+prep).ljust(4708,b'\0')
  load,l=asm('load',49152,METACT=r['METACT']+1,FREEU=r['FREEU'],EMPTYCT=r['EMPTYCT']+1,TAILSIZE=len(tail))
  image=load[:l['IRQT']-49152]+irq+body+tail
  installer,labels=asm('install',256,IMGSIZE=len(image),PUBLIC=r['API'],RETIRE=r['RETIRE'])
  installer=installer[:labels['IMAGE']-256]+image
  print('service tail',len(tail),'resident',len(m),'installer',len(installer))
  from binascii import crc_hqx
  o=0
  crc=lambda i,j:struct.pack('<H',crc_hqx(a[o+i:o+j],65535))
  rec=lambda:crc(0x11380,0x11d00)
  core=lambda:crc(0x8080,0xed80)
  assert a[o+0x11711:o+0x11713]==core()
  assert a[o+0x1428:o+0x142a]==rec()==a[o+0x8028:o+0x802a]
  x=o+0x7f80
  b=x+0x5600
  assert m[471:][:24]==bytes.fromhex('feb4200f21adb2197cb52007214d4d110001c90e26c30060')
  assert len(m)==512
  assert a[b+0x39:b+0x40]==bytes.fromhex('3eff6f260044c9')
  assert m[-7:]==a[b+0x39:b+0x40]
  hook=o+0x11380+0x147
  assert a[hook:hook+6]==bytes.fromhex('21002e11007e')
  a[hook:hook+3]=bytes.fromhex('cd0056')
  def batch(addr):
   params=dict(BASE=addr,GET=0x408b,WINDOW=0xff4f,WARM=0xff3c,UB_ENTRY=0x6000,UB_DMA=0x6cf0)
   src=''.join(f'{k} EQU {v}\n' for k,v in params.items())+(root/'src/banked/batchinput.mac').read_text()
   src=src.replace("DB 2,","DB 1,")
   return assemble(w,'z80asm','xs'+str(addr),src,addr)
  old,_=batch(0x5600)
  new,labels=batch(0xc00)
  assert len(old)==len(new)==510 and a[b:b+510]==old
  assert not any(a[x+0xc00:x+0xe00])
  a[x+0xc00:x+0xdfe]=new
  for i,prev,label in [(0x2e1,'ca4e56','XS_ZERO'),(0x2e6,'ca0056','XS_MANAGER'),(0x4dd2,'cd5e56','XS_LINE')]:
   assert a[x+i:x+i+3]==bytes.fromhex(prev)
   a[x+i+1:x+i+3]=struct.pack('<H',labels[label])
  print("XSUB",len(new),hex(labels["XS_MANAGER"]),hex(labels["XS_ZERO"]),hex(labels["XS_LINE"]),flush=True)
  a[b:b+512]=m.ljust(512,b'Z')
  assert a[0x8095:0x80a0]==bytes.fromhex('2100281100fd01cf02edb0')
  assert not any(a[0xaa4f:0xaa80])
  a[0xaa78:0xaa7c]=b'BCPB'
  a[0x809c]=0xfc
  early()
  a[o+0x11711:o+0x11713]=core()
  for i in (0x1428,0x8028):a[o+i:o+i+2]=rec()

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

 if not clean:put(b'SPAN    COM',asm('span',256)[0].ljust(64512,b'Z'))
 put(b'MMSFREE COM',asm('free',256)[0])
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
 if rc:
  if active:
   import mms_rc_image
   free=mms_rc_image.build(w,root,a,put,asm,mode,early)
   print('available',hex(free),flush=True)
  elif mode:put(b'MDTRIAL COM',asm('mdtrial',256)[0])
  if not clean:put(b'MDPROBE COM',asm('mdprobe',256)[0])
  with (w/'test.ide').open('xb') as output:output.write(a)

 else:
  put(b'MMSINIT COM',installer)
  # Keep the factory STAT layout and update only verified, equal-width text.
  for orig,repl in [(b'Unassigned common RAM',b'MMS gateway and BCPB'),
                    (b'17 bytes free in common RAM',b'common tail reserved by MMS')]:
   assert len(repl)<=len(orig) and a.count(orig)==1
   a=a.replace(orig,repl.ljust(len(orig)))
  free=131072-128-(57+(len(tail)+127)//128)*128
  assert free==122240
  if not clean:
   sweep=(src/'rc/sweep.mac').read_text().replace('LD DE,3\n','LD DE,1\n').replace('LD DE,0BC00H','LD DE,0DC80H')
   data=assemble(w,'z80asm','sweep',sweep,0xc000)[0]
   put(b'SWEEP   COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
   from mms_fdf_probe import pressure
   pressure(root,w,put,r,rc=False)
   for n in ('blocks','limits','abandon','leak','high','lifetime'):
    data=asm(n,0xc000,**({k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()} | dict(PORT=21,APP=1,META=15) if n in ('high','lifetime') else {}))[0]
    put(n.upper().ljust(8).encode()+b'COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
  (w/'disks/images').mkdir(parents=True)
  with (w/'disks/drivea.dsk').open('xb') as output:output.write(a)

 return free,active,blocks,directory,expected_image
