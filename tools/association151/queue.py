"""Exercise real SUBMIT and transactional queue publication after line input."""
import os, sys, json, time, subprocess, tempfile, hashlib
import re
from pathlib import Path
from check_banked_calls import assemble
from check_banked_cpx import Terminal, DISKDEFS, ide_header
if not __debug__:raise SystemExit('Enable Python assertions')
sim, image, output=map(lambda s:Path(s).resolve(),sys.argv[1:4])
rom=Path(os.environ['ROM']).resolve() if os.getenv('ROM') else None
here=Path(__file__).resolve().parent
prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
output.mkdir(parents=True,exist_ok=True)
for case in ('native','commit','open-abort','closed-abort'):
 with tempfile.TemporaryDirectory(dir='/tmp') as td:
  w=Path(td);data=image.read_bytes();(w/'disk').write_bytes(data)
  (w/'diskdefs').write_text(DISKDEFS)
  def cpm(tool,*args):return subprocess.check_output([tool,'-T','raw','-f','bettercpm-romwbw',*args],cwd=w)
  def put(name,data):
   (w/name).write_bytes(data);cpm('cpmcp','disk',name,'0:'+name)
  body=(here.parent/'assoc13/stop.mac').read_text()
  body=body.replace('LD A,(82H)', "LD A,'"+{'native':'S','commit':'S','open-abort':'O','closed-abort':'C'}[case]+"'")
  body=body.replace('        LD C,32','''        LD DE,READY
        LD C,9
        CALL 5
        LD DE,INPUT
        LD C,10
        CALL 5
        LD DE,AFTER
        LD C,9
        CALL 5
        LD C,32''',1)
  body=body.replace("RECORD: DB 12,'ECHO PARTIAL'\n        DS 115,0", "RECORD: DB 14,'ECHO COMMITTED'\n        DS 113,0")
  body=body.replace('        END',"READY: DB 'INPUT>','$'\nAFTER: DB 'READ OK',13,10,'$'\nINPUT: DB 255\n        DS 257,0\n        END")
  put('writer.com',assemble(w,'z80asm','writer',body,256)[0])
  put('whoami.com',assemble(w,'z80asm','whoami',(here.parent/'assoc13/guest.mac').read_text(),256)[0])
  (w/'job.sub').write_bytes(b'ECHO NATIVEQUEUE\r\nA0:WHOAMI\r\n\x1a')
  cpm('cpmcp','disk','job.sub','7:job.sub')
  command=[str(sim)]
  if rom:
   (w/'session.ide').write_bytes(ide_header((w/'disk').read_bytes())+(w/'disk').read_bytes())
   command+=['-b','-8','-c','-R','-f','-r',str(rom),'-i','session.ide']
  else:
   (w/'disks/images').mkdir(parents=True);(w/'disks/drivea.dsk').write_bytes((w/'disk').read_bytes())
   os.environ['CCP_CYCLES']=str(w/'cycles')
  t=Terminal(sim,w,command=command)
  try:
   if rom:
    t.expect(r'Boot \[H=Help\]:',480);time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
   t.expect(prompt,480)
   t.type_command('config /assoc sub s '+('submit' if case=='native' else 'writer'))
   t.expect('Association saved',40);t.expect(prompt,40)
   t.type_command('a4:');t.expect(prompt,40)
   arg={'native':'','commit':' S','open-abort':' O','closed-abort':' C'}[case]
   t.type_command('a7:job.sub'+arg)
   if case=='native':t.expect('NATIVEQUEUE',40);t.expect('HERE=A4',40)
   else:
    t.expect('INPUT>',40)
    for i in range(255):os.write(t.master,b'x');t.expect('x',5)
    t.expect('READ OK',40)
    if case=='commit':t.expect('COMMITTED',40)
    else:t.expect('ABORT NOW',40);os.write(t.master,b'\x03')
   result=t.expect(prompt,40);assert result.startswith('\rA4'),result
   t.type_command('a0:whoami');t.expect('HERE=A4',40);t.expect(prompt,40)
   t.type_command('ver');t.expect(re.escape('BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1')),40);t.expect(prompt,40)
   t.type_command('ver /v');t.expect(re.escape('BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1')),40);t.expect(r'TPA available: [0-9]+K',40);t.expect(prompt,40)
  finally:
   t.close();(output/(case+'.terminal')).write_bytes(t.data)
  assert case=='commit' or b'COMMITTED' not in t.data
  if rom:after=(w/'session.ide').read_bytes()[1024:1024+len(data)]
  else:after=(w/'disks/drivea.dsk').read_bytes()
  (w/'after').write_bytes(after)
  listing=cpm('cpmls','-l','after','0:*').decode()
  assert '$$$' not in listing and '$$q' not in listing.lower(),listing
  (output/(case+'.directory')).write_text(listing)
  print(json.dumps(dict(case=case,platform='romwbw' if rom else 'cpmsim',image=hashlib.sha256(data).hexdigest(),queue_absent=True,return_location='A4',bytes=0 if case=='native' else 255)),flush=True)
