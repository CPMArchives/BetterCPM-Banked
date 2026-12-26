from pathlib import Path
import os
p=Path('run.py')
p.write_text(p.read_text().replace('  t.close();', "  if (w/'book').exists():shutil.copyfile(w/'book','book')\n  t.close();"))
if os.getenv('CONTROLREADY'):quit()
p=Path('dispatch.mac')
s=p.read_text()
a=s.index('ARMTEST:')
b=s.index('TEMPLATE:',a)
# Hold the original application AF across the eligibility decision.
test="""        EX AF,AF'
        JR NZ,NOARM
        EX AF,AF'
"""
skip="""NOARM:  EX AF,AF'
        JP RUNAPI
"""
if os.getenv('RECHECK'):
 test=s[s.index('        LD A,D',a):s.index('TAKEIRQ:',a)].replace('KEEPHL','RUNAPI')
 skip=''
s=s[:a]+'''ARMTEST:LD SP,BACKUP+70
        EXX
        LD (SAVED),HL
        EXX
'''+test+'''TAKEIRQ:LD A,I
        LD (OLDI),A
        LD A,1
        LD (ARMED),A
        LD A,0FDH
        LD I,A
        IM 2
        EI
        NOP
        JP RUNAPI
'''+skip+s[b:]
p.write_text(s)
if os.getenv('INDEXREADY'):
 s=s.replace('        EI\n        NOP\n        JP RUNAPI','''        LD (SIX+2),IX
        LD (SIY+2),IY
        EI
        NOP
        JP RUNAPI+8''')
 p.write_text(s)
if os.getenv('WITNESS'):
 import subprocess
 p=Path('wide.mac')
 s=p.read_text().replace('        JR MORE','        JP MORE')
 needle='        CALL SNAP'
 assert s.count(needle)==1
 s=s.replace(needle,'''        LD A,(STAMP)
        ADD A,7
        LD (STAMP),A
        LD I,A
        LD H,A
        LD L,035H
        PUSH HL
        POP IX
        LD L,0D2H
        PUSH HL
        POP IY
        CALL SNAP''')
 s=s.replace('COMPARE:LD A,I','''STAMP:  DB 0
COMPARE:LD A,(STAMP)
        LD D,A
        LD E,035H
        PUSH IX
        POP HL
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD E,0D2H
        PUSH IY
        POP HL
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD A,I''')
 p.write_text(s)
 subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
if os.getenv('UNARMED'):
 import subprocess
 p=Path('wide.mac')
 s=p.read_text()
 assert s.count('0A20')==9
 p.write_text(s.replace('0A20','0A30'))
 subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
if os.getenv('ADVANCE'):
 # Move the ordinary register copies ahead of DI using the fixed bank-zero tail.
 p=Path('dispatch.mac')
 s=p.read_text().replace('ARMTEST:LD SP,BACKUP+70\n        EXX\n        LD (SAVED),HL\n        EXX','ARMTEST:LD SP,BACKUP+70')
 a=s.index('ARMTEST:')
 b=s.index('TEMPLATE:',a)
 s=s[:a]+s[a:b].replace('JP RUNAPI','JP RUNAPI+8')+s[b:]
 s=s.replace('IRQLIMIT:','''PRESAVE:LD (SAVED),HL
        LD (SIX+2),IX
        LD (SIY+2),IY
        RET
IRQLIMIT:''')
 p.write_text(s)
 p=Path('gen.py')
 s=p.read_text().replace('        LD HL,(64509)\n        EXX','        LD HL,(64509)\n        CALL 057ECH\n        EXX')
 s=s.replace(" print('irq banked size'", " assert sym['PRESAVE']==0x1e36\n print('irq banked size'")
 p.write_text(s)
 p=Path('run.py')
 s=p.read_text().replace(" a[b:b+512]=m.ljust(512,b'Z')",""" pre=bytes.fromhex('3e40d378cd361e3e32d378c9')
 assert len(m)+len(pre)+7<=512
 a[b:b+512]=(m+pre).ljust(512,b'Z')
 print('with pre-save and scratch',len(m)+len(pre)+7,flush=True)""")
 p.write_text(s)
