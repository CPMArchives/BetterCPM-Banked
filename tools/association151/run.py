import os,sys,json,hashlib,subprocess,tempfile,time,re
from pathlib import Path
from check_banked_cpx import Terminal,ide_header,DISKDEFS
from check_banked_calls import assemble

if not __debug__:raise SystemExit('Enable Python assertions')
here=Path(__file__).resolve().parent
src,root,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
rom=str(Path(os.environ['ROM']).resolve()) if os.getenv('ROM') else None
platform='romwbw' if rom else 'cpmsim'
out.mkdir(exist_ok=True,parents=True)
def run(sim,w,key,mode,size):
 disk=(root/key/'drivers.img').read_bytes()
 (w/'disk').write_bytes(disk)
 (w/'diskdefs').write_text(DISKDEFS)
 (w/'note').write_bytes(b'HELLO\r\n')
 source=(here/'line.mac').read_text()
 if os.getenv('CROSS'):source=source.replace("FCB:    DB 1,","FCB:    DB 0,")
 repetitions=int(os.getenv('REPEAT','1'))
 if repetitions>1:
  source=source.replace('        LD DE,READY', 'READNEXT: LD DE,READY',1)
  source=source.replace('        RET\nFAIL:', '        LD HL,LEFT\n        DEC (HL)\n        JP NZ,READNEXT\n        RET\nLEFT: DB '+str(repetitions)+'\nFAIL:')
 if os.getenv('WARM'):source=source.replace('        RET\nFAIL:', '        JP 0\nFAIL:')
 assemble(w,'z80asm','line',source,256)
 assemble(w,'z80asm','where',(here.parent/'assoc13/guest.mac').read_text(),256)
 for f,n in [('where.bin','0:where.com'),('line.bin','0:ln.com'),('note','7:note.sub'),('note','7:note.txt'),('note','4:note.txt')]:
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',f,n],cwd=w,check=True)
 data=(w/'disk').read_bytes()
 cross=bool(os.getenv('CROSS'))
 if cross:
  if rom:
   other=bytearray([229])*len(data);(w/'other').write_bytes(other)
   subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','other','note','7:note.txt'],cwd=w,check=True)
   other=(w/'other').read_bytes();data=bytearray(data);data[4096+30]=2;data=bytes(data)
  else:
   from check_banked_large_usb import select_fdf
   fmt=select_fdf(Path('metadata/DISK.FDF'),'MMI008')
   other=bytearray([229])*fmt.image_bytes
   def place(record,block):
    pos=(record//40*40+fmt.raw_record_map()[record%40])*128
    other[pos:pos+128]=block.ljust(128,b'\x1a')
   directory=bytearray([229])*4096
   directory[:32]=bytes([7])+b'NOTE    TXT'+bytes([0,0,0,1,2])+bytes(15)
   for i in range(32):place(i,directory[i*128:i*128+128])
   place(32,b'HELLO\r\n')
 cmd=[str(sim)]
 if rom:
  (w/'session.ide').write_bytes(ide_header(data,2 if cross else 1)+data+(other if cross else b''))
  cmd+=['-b','-8','-c','-R','-f','-r',rom,'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(w/'counter.log')
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(data)
  if cross:
   (w/'disks/images/DOC.DSK').write_bytes(other)
   os.environ['CPMSIM_WRITABLE']='DOC.DSK'
 t=Terminal(sim,w,command=cmd)
 ansi=bool(os.getenv('ANSI'))
 prompt=r'A\d+[^>\r\n]*> ' if ansi else r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
 result=dict(ansi=ansi,cross=cross,cancel=bool(os.getenv('CANCEL')),repetitions=repetitions,editing=bool(os.getenv('EDIT')),exit='JP 0' if os.getenv('WARM') else 'RET',profile=key,mode=mode,size=size,sha256=hashlib.sha256(disk).hexdigest())
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> ',480)
  if ansi:
   t.type_command('monitor ansi');t.expect(r'ANSI console, TCAP 2\.0',60);t.expect(prompt,60)
  if cross and not rom:
   t.type_command('config /set b host mmi008');t.expect('Drive changed',40);t.expect(prompt,40)
   t.type_command('mount b: doc.dsk');t.expect('read/write',40);t.expect(prompt,40)
  if mode!='direct':
   t.type_command('config /assoc '+('sub' if mode=='s' else 'txt')+' '+mode+' ln')
   t.expect('Association saved',180);t.expect(prompt,40)
  t.type_command('a4:');t.expect(prompt,40)
  t.type_command('a0:ln' if mode=='direct' else (('b7:' if cross else 'a7:')+('note.sub' if mode=='s' else 'note.txt')))
  for iteration in range(repetitions):
   t.expect('LINE>',35)
   if os.getenv('CANCEL'):
    for i in range(8):
     os.write(t.master,b'x');t.expect('x',5)
    os.write(t.master,b'\x15');t.expect('#',5);time.sleep(.15)
    os.write(t.master,b'\x03')
    break
   if os.getenv('EDIT'):
    os.write(t.master,b'z');t.expect('z',5)
    os.write(t.master,b'\x08');time.sleep(.15)
   for i in range(size):
    os.write(t.master,b'x');t.expect('x',5)
   if size<255:os.write(t.master,b'\r')
   t.expect('COUNT=%02X'%size,10)
   result['count']=size
   result['file']=t.expect('FILE (OK|BAD)',6)
  result['return']=t.expect(prompt,9)
  t.type_command('a0:where');result['location']=t.expect('HERE=A4',15);t.expect(prompt,15)
  t.type_command('ver');result['version']=t.expect(re.escape('BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1')),15);result['next']=t.expect(prompt,15)
 except Exception as exc:
  result['error']=type(exc).__name__;result['detail']=str(exc)
 finally:
  t.close()
  result['tail']=bytes(t.data[-200:]).decode('latin1')
  if (w/'seen').exists():result['trace']=(w/'seen').read_text().splitlines()
  print(json.dumps(result),flush=True)
with tempfile.TemporaryDirectory(dir='/tmp') as temp:
 sim=src
 for arg in sys.argv[4:]:
  profile,mode,size=arg.split(':')
  with tempfile.TemporaryDirectory(dir='/tmp') as td:run(sim,Path(td),profile+'/'+platform,mode,int(size))
