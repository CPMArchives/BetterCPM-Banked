"""Scratch images only. Test cold initialization of the bank-zero MMS."""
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
assert mode in ('rc63','cp63') and case in ('normal','wide','early')
tag='boot-'+case+'-'+mode
rom=lab/'RCZ80_std.rom'
factory=next(lab.glob('*/factory/'+mode[-2:]+'/drivea.dsk')) if not rc else lab/'Banked-USB.ide'
sim=lab/('rc2014-usb' if rc else 'release')
hx=lambda a:hashlib.sha256(a).hexdigest()
def defer(a,s):
 # Arm a marker at 1FFE in the same physical bank as the service.
 # The first service request stalls unless MMS cleared the table first.
 assert a[s:s+4]==bytes.fromhex('c30620c3')
 action=a[s+4:s+6]
 j=a.index(bytes.fromhex('210094110060018000edb0'),s,s+45)
 a[j:j+3]=bytes.fromhex('c3fa3f')
 wrapper=(bytes.fromhex('f5c5d5e5dde5fde53afe1fb720fe210094cd')+struct.pack('<H',0x2000+j+3-s)+
          b'\x21'+action+bytes.fromhex('220420fde1dde1e1d1c1f1c3')+action)
 assert len(wrapper)==37 and set(a[s+0x1fd3:s+8192]) in ({229},{0})
 a[s+0x1fd3:s+0x1fd3+len(wrapper)]=wrapper
 a[s+0x1ffa:s+8192]=bytes.fromhex('21fe1f36a5c9')
 a[s+4:s+6]=bytes.fromhex('d33f')
with TemporaryDirectory() as tmp:
 w=Path(tmp)
 a=bytearray(factory.read_bytes())
 print(tag, 'input',hx(a), 'sim',hx(sim.read_bytes()),flush=True)
 from binascii import crc_hqx
 o=1024 if rc else 0
 crc=lambda i,j:struct.pack('<H',crc_hqx(a[o+i:o+j],65535))
 rec=lambda:crc(0x11380,0x11d00)
 core=lambda:crc(0x8080,0xed80)
 assert a[o+0x11711:o+0x11713]==core()
 assert a[o+0x1428:o+0x142a]==rec()==a[o+0x8028:o+0x802a]
 from size import build
 wide=case=='wide'
 if case=='early':defer(a,o+0x1600)
 m=build(w,rc,wide)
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
 asm='NP EQU %d\nLEN EQU %d\n'%((239,235) if wide else (56,52))+Path('test.mac').read_text()
 enter='LD A,50\n        OUT (120),A\n        LD A,51\n        OUT (121),A' if rc else 'XOR A\n        OUT (21),A'
 leave='LD A,52\n        OUT (120),A\n        LD A,53\n        OUT (121),A' if rc else 'LD A,1\n        OUT (21),A'
 asm=asm.replace('; @enter@',enter).replace('; @leave@',leave)
 body=assemble(w,'z80asm','probe',asm,0x9000)[0]
 p=bytes.fromhex('f3210f0111009001')+struct.pack('<H',len(body))+bytes.fromhex('edb0c30090')+body
 off=0x24400 if rc else 0x24000
 assert a[off-0x4000+1:off-0x4000+12]==b'ADMTST  COM' and len(p)<=2048
 a[off:off+len(p)]=p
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
  os.environ.pop('CPMSIM_WRITABLE',None)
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
   if match:t.expect(match,40 if match=='MMS PASS' else 90)
   t.expect(prompt,70)
  check=lambda:run('admtst check','MMS PASS')
  run('admtst','MMS PASS')
  check()
  run('stat mem','63488 bytes' if low else '64512 bytes')
  prog='big'
  mark='PASS 64512'
  if not wide:
   run('config /set m ram','Drive changed')
   run('dir m:','248K FREE')
   check()
   run('pip m:big.com=a:big.com[ov]')
   prog='m:big'
  run(prog,mark)
  check()
  run('config /set h hosthd z80hdb','Drive changed')
  run('mount h: '+('usb0:/sigm/z80hdb.dsk' if rc else 'z80hdb.dsk /ro'),'mounted')
  run('type h:readme.txt','Z80HDB USB test disk')
  check()
  run('mount h: /u','Image offline')
  run('config /save','Drive assignments saved')
  check()
  run('admtst finish','MMS PASS')
  run('cold')
  run(prog,mark)
  run('admtst','MMS PASS')
  check()
  print('PASS',tag,flush=True)
 finally:
  t.close();Path(tag+'.log').write_bytes(t.data)
