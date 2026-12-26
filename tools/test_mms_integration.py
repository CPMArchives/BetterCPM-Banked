"""Build and exercise private copies of the 1.1 63K factory media."""
from pathlib import Path
import os, struct, re, time, hashlib, sys
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
from test_romwbw_system import Terminal
root=Path(__file__).resolve().parents[1]
src=root/'src/banked/mms'
rc=sys.argv[1]=='rc'
assert __debug__ and sys.argv[1] in ('cp','rc')
sim,factory=map(lambda x:Path(x).resolve(),sys.argv[2:4])
if rc:rom=Path(sys.argv[4]).resolve()
with TemporaryDirectory() as tmp:
 w=Path(tmp)
 def asm(name,addr,**values):
  text=''.join(f'{key} EQU {value}\n' for key,value in values.items())+(src/(name+'.mac')).read_text()
  data,sym=assemble(w,'z80asm',name,text,addr)
  for val,label in re.findall(r'^([a-f0-9]{4}) .{27}(\w+):',(w/(name+'.lst')).read_text(),re.M):
   sym[label]=int(val,16)
  return data,sym
 a=bytearray(factory.read_bytes())
 assert hashlib.sha256(a).hexdigest()==('b432da306c56dd50de4365fa2ec1c3f1153b7871361f98a63fa64eb205957436' if rc else '1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44')
 if rc:
  assert hashlib.sha256(rom.read_bytes()).hexdigest()=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
 else:
  a[12]=16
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
  a[o+0x11711:o+0x11713]=core()
  for i in (0x1428,0x8028):a[o+i:o+i+2]=rec()

 off=0x24400 if rc else 0x24000
 directory=off-0x4000
 used={int.from_bytes(a[i+k:i+k+2],'little') for i in range(directory,off,32) if a[i]!=229 for k in range(16,32,2)}
 def put(name,content):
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
    struct.pack_into('<H',a,row+16+2*(k//4096),number)
    pos=directory+4096*number
    a[pos:pos+4096]=chunk[k:k+4096].ljust(4096,bytes(1))

 put(b'SPAN    COM',asm('span',256)[0].ljust(64512,b'Z'))
 put(b'MMSFREE COM',asm('free',256)[0])
 active=rc and len(sys.argv)>5 and sys.argv[5].startswith('mms')
 if rc:
  if active:
   import mms_rc_image
   free=mms_rc_image.build(w,root,a,put,asm,sys.argv[5])
   print('available',hex(free),flush=True)
  elif len(sys.argv)>5:put(b'MDTRIAL COM',asm('mdtrial',256)[0])
  put(b'MDPROBE COM',asm('mdprobe',256)[0])
  (w/'test.ide').write_bytes(a)
  cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide']
 else:
  put(b'MMSINIT COM',installer)
  assert a[x+0x12f4:x+0x1303]==bytes(12)+bytes.fromhex('c3cb01')
  row=next(i for i in range(directory,off,32) if a[i+1:i+12]==b'STARTUP SUB')
  pos=directory+4096*struct.unpack_from('<H',a,row+16)[0]
  a[pos:pos+128]=(b'A0:MMSINIT\r\n'+a[pos:pos+128])[:128]
  for n in ('blocks','limits','abandon','leak','high'):
   data=asm(n,0xc000,**({k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR'.split()} | dict(PORT=21,APP=1,META=15) if n=='high' else {}))[0]
   put(n.upper().ljust(8).encode()+b'COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(a)
  cmd=[str(sim)]
 t=Terminal(sim,w,command=cmd)
 prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
 try:
  if rc:
   t.expect('Boot .*Help.*:',20);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
   t.expect('Enter = auto');os.write(t.master,b'\r')
  t.expect(prompt,15)
  if rc and len(sys.argv)>5:
   mode=sys.argv[5]
   assert mode in ('mms','mmsguard','mmsretired','mmsopen','mmstrace','mmsfast','mmsw','mmsc','mmsearly','mmsmarked','mmsloaded') or mode in ('trial','warm','cold','release','xentry','hold')
   def send(command,expected=None):
    t.type_command(command)
    if command.startswith('era '):
     t.expect('Erase.*Y/N');os.write(t.master,b'y')
    if command=='sweep':
     while True:
      result=t.expect(r'Sweep (passed|failed)|[0-9A-F]{6} ',40)
      print(result,flush=True)
      if result.startswith('Sweep'):
       assert result=='Sweep passed'
       break
    elif expected:t.expect(expected,30)
    t.expect(prompt,15)
   def reboot():
    t.expect('Boot .*Help.*:',25)
    time.sleep(.45)
    os.write(t.master,b'2')
    time.sleep(.2)
    os.write(t.master,b'\r')
    t.expect('Enter = auto')
    os.write(t.master,b'\r')
   send('assign m:=md0:', 'M:=MD0:0')
   if mode=='mmsguard':
    send('mmsinit','MD0 assigned. MMS declined')
    send('pip m:proof.txt=a:banked.txt')
    send('assign m:=')
    send('mmsinit','Directory occupied. MMS declined')
    send('mdprobe','MD0 readable')
    send('assign m:=md0:','M:=MD0:0')
    send('type m:proof.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
    send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if mode=='trial':
    send('pip m:proof.txt=a:banked.txt')
    send('assign m:=')
    send('mdtrial t','DIRECTORY IN USE')
    send('assign m:=md0:')
    send('type m:proof.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
    send('era m:proof.txt','1 FILE ERASED')
   send('assign m:=')
   send('assign m:',r'M:=\r')
   if mode in ('mmsearly','mmsmarked','mmsloaded'):
    t.type_command('mmsinit')
    reboot()
    if mode=='mmsearly':
     t.expect('Recovery refused',20)
     t.expect(prompt,15)
     send('mdprobe','MD0 unverified')
     t.type_command('restart c')
     reboot()
    else:
     t.expect('MD0 recovered',20)
    t.expect(prompt,20)
    send('mmsfree','MMS unavailable')
    send('mdprobe','MD0 readable')
    send('assign m:=md0:','M:=MD0:0')
    send('pip m:again.txt=a:banked.txt')
    send('type m:again.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
    send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if active:
    send('mmsinit','MMS active')
    send('mmsfree',f'Free bytes {free:08X}h')
    send('mrecover','Recovery refused')
    send('assign m:=md0:','Assignment unchanged')
    send('assign m:',r'M:=\r')
    if mode in ('mmsretired','mmsopen'):
     t.type_command('restart w')
     reboot()
     # The recovery guest itself reboots firmware at the selected boundary.
     reboot()
     if mode=='mmsretired':
      t.expect('Recovery refused',20)
      t.expect(prompt,20)
      send('mdprobe','MD0 unverified')
      t.type_command('restart c')
      reboot()
     t.expect(prompt,20)
     send('mmsfree','MMS unavailable')
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('pip m:again.txt=a:banked.txt')
     send('type m:again.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
     send('span','SPAN PASS')
    elif mode in ('mmsfast','mmstrace'):
     send('sweep','Sweep passed')
    elif mode=='mms':
     for command,expected in [('span','SPAN PASS'),('blocks','QC PASS'),('limits','QC PASS'),('high','PHASE PASS'),
                              ('mmsfree',f'Free bytes {free:08X}h'),('leak',None),('blocks','QC PASS'),
                              ('abandon',None),('blocks','QC PASS'),('sweep','Sweep passed'),('mmsfree',f'Free bytes {free:08X}h')]:
      print(command,flush=True)
      send(command,expected)
     for command,expected in [('submit ask','Both lines returned'),('ver','BetterCP.M Banked 1.1'),('rsx list','TPA available: 63K'),
                              ('stat mem','TPA 64512 bytes'),('path','PATH: A0:'),
                              ('pip temp.txt=banked.txt',None),('dir temp.txt','TEMP +TXT'),
                              ('type temp.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS'),
                              ('era temp.txt','1 FILE ERASED'),('dir temp.txt','NO FILE'),
                              ('mmsinit','MMS declined'),('mmsfree',f'Free bytes {free:08X}h'),
                              ('span','SPAN PASS')]:
      print(command,flush=True)
      send(command,expected)
     t.type_command('restart w')
     reboot()
     t.expect('MD0 recovered',20)
     t.expect(prompt,20)
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('dir m:','NO FILE')
     assert t.data.count(b'SPAN PASS')==2 and t.data.count(b'QC PASS')==4
     assert t.data.count(f'Free bytes {free:08X}h'.encode())==4
     assert b'NDR  2.0' in t.data and b' FAIL' not in t.data
     assert b'Read back [FROM BATCH]' in t.data and b'Read back [PRICE $5]' in t.data
    else:
     t.type_command('restart '+mode[-1])
     reboot()
     if mode=='mmsw':t.expect('MD0 recovered',20)
     t.expect(prompt,20)
     send('mmsfree','MMS unavailable')
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('assign m:=')
     if mode=='mmsc':
      send('mmsinit','Stale marker. MMS declined')
      send('mdprobe','MD0 readable')
     else:
      send('mmsinit','MMS active')
      send('mmsfree',f'Free bytes {free:08X}h')
      t.type_command('restart w')
      reboot()
      t.expect('MD0 recovered',20)
      t.expect(prompt,20)
      send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('pip m:again.txt=a:banked.txt')
     send('type m:again.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
     send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if mode=='trial':
    send('mdtrial t','BLOCKED 512 R[+]W, VERIFIED 496, RESTORED')
   elif mode=='hold':
    send('mdtrial h','496 PATTERNS OK')
    send('span','SPAN PASS')
    send('stat mem','TPA 64512 bytes')
    send('type banked.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
   else:
    t.type_command('mdtrial '+mode[0])
    t.expect('496 PATTERNS OK',30)
    t.expect('Boot .*Help.*:',25);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
    t.expect('Enter = auto');os.write(t.master,b'\r')
    t.expect(prompt,15)
   closed=mode in ('warm','hold')
   send('mdtrial v','BOUND ZERO, READ ERR_IO' if closed else 'BOUND EIGHT')
   if mode=='xentry':
    assert b'DIRECTORY IN USE' in t.data
    send('assign m:=md0:', 'M:=MD0:0')
    send('dir m:',r'POOLTEST +TMP')
    send('span','SPAN PASS')
    print('Cold restart exposed simulated payload as POOLTEST.TMP')
    sys.exit()
   assert b'256 EMPTY ENTRIES' in t.data and b'ALL PATTERNS SURVIVED' in t.data
   send('mdprobe','MD0 unverified' if closed else 'MD0 readable')
   if not closed:
    send('assign m:=md0:', 'M:=MD0:0')
    send('pip m:again.txt=a:banked.txt')
    send('type m:again.txt','BetterCP/M Banked 1.1 - RomWBW HBIOS')
   send('span','SPAN PASS')
   print(mode,'all 496 patterns intact', 'MD0 blocked' if closed else 'MD0 readable')
   sys.exit()
  if not rc:
   t.type_command('submit ask')
   t.expect('Both lines returned',20)
   t.expect(prompt,15)
  for command in (['span','ver','rsx list','stat mem','path','type banked.txt','pip temp.txt=banked.txt','dir temp.txt','era temp.txt','dir temp.txt']+(['assign m:=md0:','pip m:proof.txt=a:banked.txt','dir m:','mdprobe','assign m:=','assign m:','mdprobe','assign m:=md0:','dir m:','type m:proof.txt','span','mmsfree','info'] if rc else ['mmsfree','mmsinit','mmsfree','blocks','limits','high','mmsfree','leak','blocks','abandon','blocks','span','info','mmsfree'])):
   t.type_command(command)
   if command.startswith('era '):
    t.expect('Erase.*Y/N');os.write(t.master,b'y')
   t.expect(prompt,6)
 finally:
  t.close()
  Path('integration-'+(sys.argv[5] if rc and len(sys.argv)>5 else sys.argv[1])+'.log').write_bytes(t.data)
 log=bytes(t.data).replace(b'\r',b'')
 assert log.count(b'SPAN PASS')==2 and b'TPA available: 63K' in log
 assert b'TEMP     TXT' in log and b'1 FILE ERASED' in log and b'A0: NO FILE' in log
 assert b' FAIL' not in log
 if rc:
  assert b'HBIOS application banks: 3' in log
  before,after=log.split(b'\nM:=\n',1)
  for stage in (before,after):
   assert stage.count(b'MD0 readable via HBIOS. MMS refused.')==1
   assert stage.count(b'M:=MD0:0')==1 and b'PROOF    TXT' in stage
  assert b'BetterCP/M Banked 1.1 - RomWBW HBIOS' in after
  assert b'MMS unavailable' in after
  print('PASS: unassigned MD0 remains accessible. No MMS claim or active RC service test.')
 else:
  assert b'Read back [FROM BATCH]' in log and b'Read back [PRICE $5]' in log
  assert log.count(b'MMS active')==1 and log.count(b'MMS declined')==1
  assert log.count(b'QC PASS')==4 and log.count(b'PHASE PASS')==1
  free=131072-128-(57+(len(tail)+127)//128)*128
  assert log.count(f'Free bytes {free:08X}h'.encode())==4
  print('PASS: active cpmsim, free bytes',free)
