from pathlib import Path as P
import sys,os
base=P('../../mmsirqspace')
sys.path.insert(0,str(base.resolve()))
exec((base/'observe.py').read_text())
if sys.argv[1]!='rc' or os.getenv('PRIOR'):quit()
from layout import asm
import subprocess
subprocess.run(['z80asm','-fb','-onew.bin','-lnew.lst','../../mmsirqgap/gap.mac'],check=True)
br=P('new.bin').read_bytes()
assert len(br)==155 and br[120:]==P('br.bin').read_bytes()[120:]
p=P('run.py')
s=p.read_text()
idx=s.index(' assert len(sw)==768')
s=s[:idx]+''' new=Path('new.bin').read_bytes()
 a[0x5e00:0x5e7a]=new[:122]
 for i,old,dest in [(0x5a46,'c343fd',0xfd42),(0x5aa5,'c359fd',0xfd4f),(0x5b6d,'3a12f4',0xfd5d)]:
  assert a[i:i+3]==bytes.fromhex(old)
  a[i:i+3]=struct.pack('<BH',195,dest)
''' +s[idx:]
p.write_text(s)
if os.getenv('LATEONLY'):quit()
p=P('dispatch.mac')
s=p.read_text()
a=s.index('ARMTEST:')
b=s.index('TEMPLATE:',a)
s=s[:a]+'''ARMTEST:LD SP,BACKUP+70
        LD A,D
        CP 0A2H
        JP NZ,KEEPHL
        INC DE
        LD A,(DE)
        DEC DE
        AND 0FEH
        CP 4
        JP NZ,KEEPHL
TAKEIRQ:LD A,I
        LD (OLDI),A
        LD A,0FDH
        LD I,A
        IM 2
        EI
        LD A,1
        LD (ARMED),A
KEEPHL: EXX
        LD (SAVED),HL
        EXX
        JP RUNAPI
'''+s[b:]
a=s.index('API:    EXX')
b=s.index('LEND:',a)
s=s[:a]+'''API:    JP ARMTEST
        DS 2,0
BORROW: LD SP,BACKUP+70
        JP RUNAPI
'''+s[b:]
p.write_text(s)
