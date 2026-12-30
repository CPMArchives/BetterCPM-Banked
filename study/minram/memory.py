"""One isolated 128 KiB mapping test and two firmware truncation controls."""
from pathlib import Path
from test_romwbw_system import Terminal
from check_banked_calls import assemble
import tempfile,os,subprocess,shutil,time
base=Path.cwd()
with tempfile.TemporaryDirectory() as tmp:
 w=Path(tmp)
 (w/'disks/images').mkdir(parents=True)
 # Fit a self-relocating probe into the actual 128-byte boot sector.
 code='''        ASEG
        ORG 0
        DI
        LD A,128
        OUT (22),A
        LD A,3
        OUT (20),A
        LD HL,START
        LD DE,0E000H
        LD BC,LAST-START
        LDIR
        JP 0E000H
START:  LD SP,0FC00H
        LD HL,0BEEFH
        PUSH HL
        IN A,(20)
        CP 3
        JR NZ,BAD
        IN A,(22)
        CP 128
        JR NZ,BAD
        LD B,3
PUT:    LD A,B
        DEC A
        OUT (21),A
        LD (0),A
        CPL
        LD (07FFFH),A
        DJNZ PUT
        LD B,3
GET:    LD A,B
        DEC A
        OUT (21),A
        LD HL,0
        CP (HL)
        JR NZ,BAD
        CPL
        LD HL,07FFFH
        CP (HL)
        JR NZ,BAD
        DJNZ GET
        POP HL
        LD DE,0BEEFH
        OR A
        SBC HL,DE
        JR NZ,BAD
        LD A,'P'
        OUT (1),A
        HALT
BAD:    LD A,'F'
        OUT (1),A
        HALT
LAST:   NOP
        END
'''
 # Exercise a private unavailable response while stacks and bank sentinels are live.
 code=code.replace('        POP HL','''        CALL 0E000H+NOTHERE-START
        CP 255
        JR NZ,BAD
        LD A,H
        OR L
        OR D
        OR E
        JR NZ,BAD
        POP HL''').replace('LAST:   NOP','NOTHERE:LD HL,0\n        LD DE,0\n        LD A,255\n        RET\nLAST:   NOP')
 for count in (2,3):
  data=assemble(w,'z80asm','model',code.replace('LD A,3','LD A,'+str(count)),0)[0]
  assert len(data)<=128
  (w/'disks/drivea.dsk').write_bytes(data.ljust(128,b'\0'))
  t=Terminal(base/'bin/linear',w,command=[str(base/'bin/linear')])
  try:t.expect('Booting.*?[PF]\\s+INT disabled' if False else r'\s[PF]\s+INT disabled',5)
  finally:
   t.close();(base/'logs'/f'model{count}.log').write_bytes(t.data)
  print(count,len(data),bytes(t.data)[-100:])
if not (base/'bin/short').exists():quit()
with tempfile.TemporaryDirectory() as tmp:
 w=Path(tmp);shutil.copy(base/'rc-MMS.ide',w/'test.ide')
 for pages in (62,63,64):
  os.environ["PAGES"]=str(pages)
  sim=base/'bin/short'
  t=Terminal(sim,w,command=[str(sim),'-b','-a','-f','-r',str(base/'rom'),'-i','test.ide'])
  try:
   t.expect('Boot .*Help.*:',45)
   result='menu'
  except AssertionError:result='no menu'
  finally:
   t.close();(base/'logs'/f'physical{pages}.log').write_bytes(t.data)
  print(pages,result,len(t.data))
