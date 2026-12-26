from pathlib import Path as P
import os
if os.getenv('LATE'):quit()
p=P('dispatch.mac')
s=p.read_text()
# The test profile only arms requests on the A2 page, for selectors 4 and 5.
s=s.replace('BORROW: LD SP,BACKUP+70\n        JP RUNAPI','BORROW: LD SP,BACKUP+70\n        JP ARMTEST')
s=s[:s.index('GO:     LD A,D\n        CP 0A2H')]+'''GO:     JP LEND
'''+s[s.index('RELEASEX:'):]
s=s.replace('        CALL REGS\n        JP RETURNX','        CALL REGS\n        CALL CLOSEIRQ\n        JP RETURNX')
s=s.replace('TAKEIRQ:LD A,1','''ARMTEST:LD A,D
        CP 0A2H
        JP NZ,RUNAPI
        INC DE
        LD A,(DE)
        DEC DE
        AND 0FEH
        CP 4
        JP NZ,RUNAPI
TAKEIRQ:LD A,1''').replace('        EI\n        JP LEND','        EI\n        JP RUNAPI')
# Avoid an 8-byte nested parse path on the 22-byte validation stack.
s=s.replace('        PUSH BC\n        LD A,C\n        CALL PARSE\n        POP BC','''        LD (PARSEBC+1),BC
        LD A,C
        CALL PARSE
PARSEBC:LD BC,0''')
s=s.replace('GIVEIRQ:DI','''GIVEIRQ:CALL CLOSEIRQ
        JP UNBORROW
CLOSEIRQ:DI''').replace('JP Z,OUTIRQ','JR Z,SHUT').replace('        EXX\n        POP AF\n        JP UNBORROW','        EXX\nSHUT:   POP AF\n        RET')
assert 'SHUT:' in s and 'PARSEBC:' in s and 'CALL CLOSEIRQ' in s
p.write_text(s)
# Optional isolated stress clients. No change to the ordinary test image.
import subprocess
p=P('wide.mac')
s=p.read_text()
if os.getenv('BADREQ'):
 s=s.replace('        LD HL,TABLE','''        LD HL,0400H
        CALL REJECT
        LD HL,0501H
        CALL REJECT
        LD HL,TABLE''',1)
 s=s.replace('MARK:   DB','''REJECT: LD (0A200H),HL
        LD (RPAIR+1),HL
        LD A,H
        ADD A,A
        ADD A,175
        LD (MARK),A
        CALL SNAP
        LD A,(MARK)
        OUT (115),A
        CALL ENTER
        OR A
        JP Z,FAIL
        LD A,(MARK)
        INC A
        OUT (115),A
        CALL COMPARE
        CALL NATIVE
        LD HL,(0A200H)
RPAIR:  LD DE,0
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD A,237
        OUT (115),A
        RET
MARK:   DB''')
if os.getenv('PADDED'):
 s=s.replace('        LD HL,TABLE','''        LD HL,STRESS
        LD DE,0B900H
        LD BC,STEND-STRESS
        LDIR
        LD A,0C3H
        LD (0FDC3H),A
        LD HL,0B900H
        LD (0FDC4H),HL
        LD HL,TABLE''',1)
 s=s.replace('EXIT:   DI','''EXIT:   DI
        LD A,0F5H
        LD (0FDC3H),A
        LD HL,021E5H
        LD (0FDC4H),HL''')
 s=s.replace('MARK:   DB','''STRESS: PUSH AF
        PUSH HL
'''+5*'        PUSH AF\n'+'''        LD HL,(0FDC6H)
        IN A,(129)
        LD (HL),A
        LD A,L
        CP 11H
        JR Z,PADEND
        INC A
        LD (0FDC6H),A
PADEND:
'''+5*'        POP AF\n'+'''        POP HL
        POP AF
        EI
        RETI
STEND:
MARK:   DB''')
p.write_text(s)
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
