"""Run the banked Q5 residence study on disposable media only."""
from pathlib import Path
import os,shutil,sys,time,hashlib,struct,re
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
from check_banked_large_usb import sample
from test_romwbw_system import Terminal
lab=Path(os.environ['LAB']).resolve()
mode=sys.argv[1]
rc=mode.startswith('rc')
low=mode.endswith('62')
case=sys.argv[2]
assert case in ('study','alias')
assert __debug__
assert mode in ('cp63','rc63')
tag='boot-'+case+'-'+mode
rom=lab/'RCZ80_std.rom'
factory=next(lab.glob('*/factory/'+mode[-2:]+'/drivea.dsk')) if not rc else lab/'Banked-USB.ide'
sim=lab/('rc2014-usb' if rc else 'release')
hx=lambda a:hashlib.sha256(a).hexdigest()
with TemporaryDirectory() as tmp:
 w=Path(tmp)
 a=bytearray(factory.read_bytes())
 os.environ.pop('MMS_ALIAS',None)
 if case=='alias':os.environ['MMS_ALIAS']='1'

 sim=Path('rcplus' if rc else 'cpplus').resolve()
 print(tag, 'input',hx(a), 'sim',hx(sim.read_bytes()),flush=True)
 from binascii import crc_hqx
 o=1024 if rc else 0
 crc=lambda i,j:struct.pack('<H',crc_hqx(a[o+i:o+j],65535))
 rec=lambda:crc(0x11380,0x11d00)
 core=lambda:crc(0x8080,0xed80)
 assert a[o+0x11711:o+0x11713]==core()
 assert a[o+0x1428:o+0x142a]==rec()==a[o+0x8028:o+0x802a]
 from size import build
 m=build(w,rc)
 print('units',65536,flush=True)
 Path(tag+".lst").write_bytes((w/"mms.lst").read_bytes())
 print('size',len(m),flush=True)
 x=o+0x7f80
 b=x+0x5600
 assert len(m)<=512
 assert a[b+0x39:b+0x40]==bytes.fromhex('3eff6f260044c9')
 assert m[-7:]==a[b+0x39:b+0x40]
 hook=o+0x11380+0x147
 assert a[hook:hook+6]==bytes.fromhex('21002e11007e')
 a[hook:hook+3]=bytes.fromhex('cd0056')
 for i,old,new in [(0x2e1+rc,'ca4e56',a[b+0x53:b+0x55]),(0x2e6+rc,'ca0056',struct.pack('<H',0x5600+len(m)-7)),(0x4dd2-rc,'cd5e56',bytes.fromhex('0060'))]:
  assert a[x+i:x+i+3]==bytes.fromhex(old)
  a[x+i+1:x+i+3]=new
 a[b:b+512]=m.ljust(512,b'Z')
 a[o+0x11711:o+0x11713]=core()
 for i in (0x1428,0x8028):a[o+i:o+i+2]=rec()
 from gen import build_clients
 p,q,r=build_clients(w,rc,tag)
 off=0x24400 if rc else 0x24000
 assert a[off-0x4000+1:off-0x4000+12]==b'ADMTST  COM' and len(p)<=4096 and len(q)<=4096
 directory=off-0x4000
 # The first two files each own one 4 KiB block.
 j=directory+32
 assert a[j+1:j+12]==b'ANSITST COM' and a[j+16:j+32]==bytes([5])+bytes(15)
 a[directory+15]=(len(p)+127)//128
 a[j:j+12]=b'\0Q5CHECK COM'
 a[j+15]=(len(q)+127)//128
 a[off+4096:off+4096+len(q)]=q
 a[off:off+len(p)]=p
 j=directory+64
 assert a[j+1:j+12]==b'ASK     COM' and a[j+16:j+32]==bytes([6])+bytes(15) and len(r)<=4096
 a[j:j+12]=b'\0MMSPAGESCOM'
 a[j+15]=(len(r)+127)//128
 a[off+8192:off+8192+len(r)]=r
 print('pages',len(r),flush=True)

 if rc:
  assert hx(rom.read_bytes())=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
  (w/'test.ide').write_bytes(a)
  shutil.copyfile(lab/'Banked-USB.img',w/'usb.img')
  os.environ['RC2014_USB0']=str(w/'usb.img')
  cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide']
 else:
  (w/'disks/images').mkdir(parents=True)
  sample(w/'disks/images','Z80HDB')
  (w/'disks/drivea.dsk').write_bytes(a)
  cmd=[str(sim)]
  os.environ['CPMSIM_WRITABLE']='Z80HDB.DSK'
 t=Terminal(sim,w,command=cmd)
 prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
 try:
  if rc:
   t.expect('Boot .*Help.*:',25); time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
   t.expect('Enter = auto');os.write(t.master,b'6' if low else b'\r')
   t.expect('62K / manual' if low else '63K / qualified RCZ80')
  t.expect(prompt,80)
  def run(command,match=''):
   print(command,flush=True);t.type_command(command)
   if match=='MMS PASS':
    t.expect('MMS (PASS|FAIL.)',600)
    assert b'MMS FAIL' not in t.data
   elif match:t.expect(match,600 if 'MMS' in match else 160)
   t.expect(prompt,70)
  if rc:assert len(m)<=505
  run('admtst','MMS PASS')
  if case=='alias':
   run('q5check','MMS PASS')
   run('mmspages','MMS FAIL')
   print('ALIAS DETECTED',flush=True)
   sys.exit(0)
  run('stat mem','64512 bytes')
  for n in range(2):
   run('big','PASS 64512')
   run('config /set h hosthd z80hdb','Drive changed')
   run('mount h: '+('usb0:/sigm/z80hdb.dsk' if rc else 'z80hdb.dsk'),'mounted')
   run('type h:readme.txt','Z80HDB USB test disk')
   run('pip h:probe.com=a:ver.com[ov]')
   run('dir h:probe.com','PROBE')
   t.type_command('era h:probe.com')
   t.expect('Erase.*Y/N',100)
   os.write(t.master,b'Y')
   t.expect(prompt,120)
   run('mount h: /u','Image offline')
   run('config /save','Drive assignments saved')
   run('q5check','MMS PASS')
   run('mmspages','MMS PASS')
   if n==0:
    run('cold')
    run('admtst','MMS PASS')
  print('PASS',tag,flush=True)
 finally:
  t.close();Path(tag+'.log').write_bytes(t.data)
  if (w/'watch').exists():shutil.copyfile(w/'watch',tag+'.trace')
