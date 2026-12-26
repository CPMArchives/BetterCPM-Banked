from pathlib import Path as P
import sys
irq=sys.argv[1]=='irq'
p=P('dispatch.mac')
s=p.read_text()
def sub(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
sub('COUNTX: LD DE,LENGTH','''COUNTX: LD B,A
        XOR A
        LD (WIDE),A
        LD A,B
        LD DE,LENGTH''')
sub('        LD A,(HL)\n        INC HL\n        OR (HL)\n        INC HL\n        JR NZ,INVALIDX','''        LD A,(HL)
        LD (WIDE),A
        INC HL
        LD A,(HL)
        INC HL
        OR A
        JR NZ,INVALIDX''')
sub('CHECKR: CALL NORMAL','''WIDE EQU SCALARS+27
CHECKR: CALL NORMAL''')
sub('''        OR A
        RET NZ
        EX DE,HL
        LD DE,(LENGTH)
        SBC HL,DE
        RET''','''        EX DE,HL
        LD DE,(LENGTH)
        SBC HL,DE
        LD HL,WIDE
        SBC A,(HL)
        RET''')
sub('IOLOOP: LD HL,(LEFT)\n        LD A,H','''IOLOOP: LD HL,(LEFT)
        LD A,(WIDE)
        OR H''')
sub('        JR NC,PARTOK\n        LD BC,(LEFT)','''        JR NC,PARTOK
        LD A,(WIDE)
        OR A
        JR Z,SHORTX
        DEC A
        LD (WIDE),A
        JR PARTOK
SHORTX: LD BC,(LEFT)''')
sub('''        XOR A
        LD (UPPER),A
        LD HL,(OFFSET)''','''        LD A,(WIDE)
        LD (UPPER),A
        XOR A
        LD (WIDE),A
        LD HL,(OFFSET)''')
sub('        LD BC,(LENGTH)\n        LD D,0','''        LD BC,(LENGTH)
        LD A,(UPPER)
        LD D,A''')
# Reset before internal RESIZE calls use IOLOOP, even after rejected operations.
sub('RESIZE: CALL NORMAL','''RESIZE: XOR A
        LD (WIDE),A
        CALL NORMAL''')
# Test-only interrupt opening for COPY/FILL from the dedicated IM2 guest.
if irq:
 sub('GO:     JP DISPATCH','''GO:     LD A,D
        CP 0A2H
        JP NZ,DISPATCH
        LD A,C
        AND 0FEH
        CP 4
        JP NZ,DISPATCH
        EI
        JP DISPATCH''')
 sub('ENDCALL:PUSH AF','ENDCALL:DI\n        PUSH AF')
p.write_text(s)
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
import cases
with TemporaryDirectory() as tmp:
 src=P(cases.__file__).with_name('guest.mac').read_text().replace('@TABLE',cases.table())
 src=src.replace('@DRAIN','        LD A,181\n        OUT (115),A\n        EI\n        NOP\n        NOP\n        DI' if irq else '')
 P('wide.mac').write_text(src)
 d=assemble(P(tmp),'z80asm','wide',src,256)[0]
 P('wide.bin').write_bytes(d)
 print('wide client',len(d),flush=True)
p=P('run.py')
s=p.read_text().replace(" put(b'WRAP", " put(b'WIDE    COM',Path('wide.bin').read_bytes())\n put(b'WRAP").replace("  print('PASS ABI","  run('wide','MMS WIDE (PASS|FAIL)')\n  assert b'MMS WIDE PASS' in t.data\n  print('PASS ABI").replace("  if (w/'watch')","  if (w/'events').exists():shutil.copyfile(w/'events','events')\n  if (w/'watch')")
p.write_text(s)
