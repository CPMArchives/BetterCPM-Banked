from banked_mms import module,system_commands,ROOT,SRC
from pools import specialize,bounded
from test_romwbw_system import Terminal
from check_banked_calls import assemble
from pathlib import Path
import tempfile,os,time,sys,struct,re,traceback
base=Path.cwd()
lab=Path(__file__).resolve().parent
def run(key):
 rc=key.startswith('r');mode=key[1:];n=int(mode) if mode.isdigit() else 0
 low=mode=='low';enabled=mode not in ('plain','lowcp') and (rc or not low)
 source=base/('rc-MMS.ide' if enabled else 'rc.ide') if rc else Path(os.environ['CP'])/('62' if low else 'mms' if enabled else '63')/'drivea.dsk'
 a=bytearray(source.read_bytes());directory=131072+1024*rc
 rows=range(directory,directory+16384,32)
 used={k for i in rows if a[i]!=229 for k in struct.unpack_from('<8H',a,i+16)}
 def put(file,data,replace=False):
  name,ext=file.upper().split('.');tag=b'\0'+(name.ljust(8)+ext.ljust(3)).encode()
  assert len(tag)==12
  for i in rows:
   if a[i:i+12]==tag:
    assert replace,file
    a[i]=229
  for j in range(0,len(data),32768):
   i=next(i for i in rows if a[i]==229);b=data[j:j+32768];count=(len(b)+127)//128
   a[i:i+32]=tag+bytes([j//16384+(count>128),0,0,(count-1)%128+1])+bytes(16)
   for k in range(0,len(b),4096):
    v=next(x for x in range(8,2000) if x not in used);used.add(v)
    struct.pack_into('<H',a,i+16+k//2048,v);p=directory+4096*v;a[p:p+4096]=b[k:k+4096].ljust(4096,b'\0')
 with tempfile.TemporaryDirectory() as temp:
  w=Path(temp);tform=specialize(rc,n) if n else None
  active_fix=bool(os.getenv("FIX") and (n or mode=="full"))
  if active_fix: tform=bounded(rc,n)
  if n or active_fix:
   for f,d in system_commands(w,rc=rc,transform=tform).items():put(f,d,True)
   if not rc:
    assert a[0xd580:0xd780]==module(w,'fixed',0x5600)[0]
    import binascii
    checksum=lambda:binascii.crc_hqx(a[0x8080:0x8080+218*128],65535)
    assert struct.unpack_from("<H",a,0x11711)[0]==checksum()
    a[0xd580:0xd780]=module(w,'fixed',0x5600,transform=tform)[0]
    struct.pack_into("<H",a,0x11711,checksum())
    struct.pack_into("<H",a,0x8028,binascii.crc_hqx(a[0x11380:0x11380+19*128],65535))
    a[0x1428:0x142a]=a[0x8028:0x802a]
    a[12]=12+(n or 4)
  if mode.startswith('bank'):a[12]=int(mode[4:])
  if mode=='bad':a[next(i for i in rows if a[i:i+12]==(b'\0MRECOVERCOM' if rc else b'\0MMSINIT COM'))]=229
  def guest(name,data):
   put(name+'.com',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
  sdk=ROOT/'sdk/banked/mms'
  for f in ['calls.inc','mms.inc']:(w/f).write_bytes((sdk/f).read_bytes())
  put('sdkmap.com',assemble(w,'z80asm','sdkmap',(sdk/'map.mac').read_text().replace('        INCLUDE mms.inc',(sdk/'mms.inc').read_text()).replace('        INCLUDE calls.inc',(sdk/'calls.inc').read_text()),256)[0])
  put('mmsfree.com',module(w,'free',256)[0])
  _,r=module(w,'resident',924,rc=rc,transform=tform)
  values={k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()}
  values.update(dict(PORT=120,APP=52,META=49) if rc else dict(PORT=21,APP=1,META=11+n if n else 15))
  def ledger(name,s):
   if name=='high' and n:
    a=s.index('        IF PORT EQ 120',s.index('LEDGER:'));b=s.index('        DW 8704',a)
    s=s[:a]+f'        DB {1+rc},128\n        DW {32768*(n%2)},{n//2},{(32768*n-8832)%65536},{(32768*n-8832)//65536},128,0\n'+s[b:]
    if n==1:
     s=s.replace('LD DE,LARGE\n        CALL OK','LD DE,LARGE\n        CALL TRY\n        CP 9\n        JP NZ,FAIL\n        JP SKIPBIG').replace('CP 11\n        JP NZ,FAIL','CP 11\n        JP NZ,FAIL\nSKIPBIG:')
   return s
  for f in ('blocks' ,'limits','high','lifetime','leak','abandon'):
   guest(f,module(w,f,0xc000,transform=ledger,**(values if f in ('high','lifetime') else {}))[0])
  maximum=n*32768-9088 if n else (244736 if rc else 121984)
  sweep=(SRC/'rc/sweep.mac').read_text().replace('LD DE,3\n',f'LD DE,{maximum>>16}\n').replace('LD DE,0BC00H',f'LD DE,{maximum&65535}')
  guest('sweep',assemble(w,'z80asm','sweep',sweep,0xc000)[0])
  # GUESTS
  import probe
  probe.make(w,guest,put,n or mode=="full",maximum,rc,n)
  (w/'disks/images').mkdir(parents=True)
  (w/('test.ide' if rc else 'disks/drivea.dsk')).write_bytes(a);del a
  sim=base/'bin'/('rc2014' if rc else 'linear')
  t=Terminal(sim,w,command=[str(sim)]+(['-b','-a','-f','-r',str(base/'rom'),'-i','test.ide'] if rc else []))
  prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
  def send(line):
   print(key,line,flush=True);start=len(t.data);t.type_command(line);t.expect(prompt,160 if rc else 18)
   msg=t.data[start:].split(b'\n',1)[-1].split(b'A0 [ROOT]>')[0].decode('latin1').strip();print(msg,flush=True);return msg
  try:
   if rc:
    t.expect('Boot .*Help.*:',30);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
    t.expect('Enter = auto');os.write(t.master,b'6' if low else b'\r')
   t.expect(prompt,260 if rc else 18)
   if rc and mode=='full':
    for line in ('detect','raw','config /show','stat mem detail','mmsfree','sdkmap'):send(line)
   if rc and (n or mode=='full'):
    for c in ['assign m:=md0:','assign m:=','mmsinit']:send(c)
   if commands:=os.getenv('CMDS'):
    for c in commands.split(','):send(c)
    return
   active=n or mode=='full'
   edge='max62' if rc and low else 'big'
   for c in ['detect','raw','stub','config /show','stat mem','stat mem detail','mmsfree','sdkmap','ver /v',edge,'cpx list']:send(c)
   if active:
    for c in ['blocks','limits','lifetime','lifetime','high','exhaust','boundary','sweep']+(['sixty'] if maximum>=65536 else [])+['leak','mmsfree','abandon','mmsfree']:send(c)
   if mode not in ('bad','bank13','bank14','bank15'):
    assert 'RSX updated' in send('rsx load shell')
    t.type_command('menu')
    for keypress,word in [('1','Menu ('),('x','Files ('),('x','Menu (')]:
     t.expect(re.escape(word+'number, P pause, X exit) '),60)
     os.write(t.master,keypress.encode())
    t.expect(prompt,60)
    assert 'RSX updated' in send('rsx unload shll')
    for index in range(6):
     assert 'RSX updated' in send('rsx load shell')
     assert 'RSX updated' in send('rsx unload shll')
    assert 'RSX rejected' in send('rsx load shell')
    send(edge);send('detect')
   if n or mode=='bank12':
    send('cold')
    send('detect')
    if rc:
     for c in ['assign m:=md0:','assign m:=','mmsinit','mmsfree']:send(c)
  finally:
   t.close();(base/'logs'/(key+'.log')).write_bytes(t.data)
if __name__=='__main__':
 for key in sys.argv[1:]:
  try:run(key)
  except Exception:traceback.print_exc();sys.exit(1)
