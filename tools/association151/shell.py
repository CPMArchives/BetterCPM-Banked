"""Ordinary SHLL interoperability after buffered input on corrected images.

COMPOSED CP RC ROM OUTPUT. Rejects unmatched installed continuation bindings
before booting any test image. Uses printable x input and a normal ECHO command.
"""
import re
from pathlib import Path
import os,sys,subprocess,tempfile,json,time,hashlib
from check_banked_calls import assemble
from check_banked_cpx import Terminal,DISKDEFS,ide_header
if not __debug__:raise SystemExit('Enable Python assertions')
root,cp,rc,rom,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
out.mkdir(parents=True,exist_ok=False)
prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
for machine,sim in [('cpmsim',cp),('romwbw',rc)]:
 for mode,k in [('base',62),('plain',63),('base',63),('tc',63)]:
  image=root/mode/f'{machine}-{k}/drivers.img';data=image.read_bytes()
  # This recipe only accepts the corrected shipped shell overlay.
  assert bytes.fromhex('e1c35d25') in data[32768:61440]
  assert bytes.fromhex('e1c38d24') not in data[32768:61440]
  for count in (0,8,255):
   key=f'{mode}-{machine}-{k}-{count}'
   with tempfile.TemporaryDirectory(dir='/tmp') as td:
    w=Path(td);(w/'disk').write_bytes(data);(w/'diskdefs').write_text(DISKDEFS)
    source=f'''        ASEG
        ORG 100H
        CALL SHOPEN
        JP C,FAIL
        JP NZ,SHEXIT
        LD DE,READY
        LD C,9
        CALL 5
        LD DE,INPUT
        LD C,10
        CALL 5
        LD A,(INPUT+1)
        CP {count}
        JP NZ,FAIL
        LD HL,INPUT+2
        LD B,{count}
        LD A,B
        OR A
        JR Z,CANARY
VERIFY: LD A,(HL)
        CP 'x'
        JP NZ,FAIL
        INC HL
        DJNZ VERIFY
CANARY: LD A,(LIMIT)
        CP 165
        JP NZ,FAIL
        LD DE,OK
        LD C,9
        CALL 5
        LD HL,COMMAND
        CALL SHRUN
FAIL:   LD DE,BAD
        LD C,9
        CALL 5
        JP 0
READY:  DB 'INPUT>','$'
OK:     DB 'INPUT OK',13,10,'$'
BAD:    DB 'FUNCTIONAL CHECK FAILED',13,10,'$'
COMMAND: DB 15,'ECHO SHELLCHECK'
INPUT:  DB 255,0
        DS 255,0
LIMIT:  DB 165
'''+Path('sdk/banked/shell/shell.inc').read_text()+'\n        END\n'
    # ECHO(4)+space(1)+SHELLCHECK(10)=15 bytes.
    code,_=assemble(w,'z80asm','shellcheck',source,256)
    (w/'scheck.com').write_bytes(code)
    where,_=assemble(w,'z80asm','where',Path('tools/assoc13/guest.mac').read_text(),256);(w/'where.com').write_bytes(where)
    for name in ('scheck.com','where.com'):
     subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',name,'0:'+name],cwd=w,check=True)
    cmd=[str(sim)]
    if machine=='romwbw':
     raw=(w/'disk').read_bytes();(w/'session.ide').write_bytes(ide_header(raw)+raw)
     cmd+=['-b','-8','-c','-R','-f','-r',str(rom),'-i','session.ide']
    else:
     (w/'disks/images').mkdir(parents=True);(w/'disks/drivea.dsk').write_bytes((w/'disk').read_bytes())
    t=Terminal(sim,w,command=cmd)
    try:
     if machine=='romwbw':
      t.expect(r'Boot \[H=Help\]:',180);time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
     t.expect(prompt,480)
     t.type_command('rsx load shell');t.expect('RSX updated',40);t.expect(prompt,40)
     t.type_command('a4:');t.expect(prompt,40)
     t.type_command('a0:scheck');t.expect('INPUT>',40)
     for i in range(count):os.write(t.master,b'x');t.expect('x',5)
     if count<255:os.write(t.master,b'\r')
     t.expect('INPUT OK',40);t.expect(r'SHELLCHECK\r',40);t.expect(prompt,40)
     t.type_command('a0:where');t.expect('HERE=A4',40);t.expect(prompt,40)
     t.type_command('ver');t.expect(re.escape('BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1')),40);t.expect(prompt,40)
     assert b'FUNCTIONAL CHECK FAILED' not in t.data
    finally:
     t.close();(out/(key+'.terminal')).write_bytes(t.data)
    print(json.dumps(dict(profile=mode+'/'+machine+'-'+str(k),count=count,input_content='checked',application_canary='unchanged',queued_command='ECHO SHELLCHECK',return_location='A4',image_sha256=hashlib.sha256(data).hexdigest())),flush=True)
