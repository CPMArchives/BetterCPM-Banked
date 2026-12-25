"""Apply once after mmsserial G preparation. Run in the guest build directory."""
from pathlib import Path as P
import sys
v=sys.argv[1]
def edit(file,old,new):
 p=P(file)
 s=p.read_text()
 assert old in s,old
 p.write_text(s.replace(old,new))
for file in ('services.mac','dispatch.mac'):
 edit(file,'7894','7897')
 edit(file,'LD DE,-10','LD DE,-7')
p=P('services.mac')
s=p.read_text()
p.write_text(s[:s.index('PTR:')]+'''PTR:    LD E,A
        LD D,0
        LD H,D
        LD L,E
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        EX DE,HL
        PUSH BC
        LD BC,01EE0H
        ADD HL,BC
        POP BC
        OR A
        SBC HL,DE
        RET
'''+s[s.index('BOUND:'):])
p=P('dispatch.mac')
s=p.read_text().replace('CP 224','CP 255')
s=s[:s.index('LOOK:')]+'''LOOK:   PUSH BC
        EX DE,HL
        LD A,(WIDTH)
        LD C,A
        LD B,0
        LD HL,0501H
; CPIR filters by low byte only. Continue on collisions or dead slots.
AGAIN:  LD A,(DE)
        CPIR
        JR NZ,ABSENT
        PUSH BC
        PUSH HL
        PUSH DE
        DEC HL
        LD C,L
        INC H
        INC DE
        LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC H
        INC DE
        LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC DE
        LD A,(DE)
        LD B,A
        LD A,C
        CALL LOCATE
        JR C,MISS
        LD A,B
        CP (IX+1)
        JR NZ,MISS
        LD A,C
        POP DE
        POP HL
        POP BC
        POP BC
        OR A
        RET
MISS:   POP DE
        POP HL
        POP BC
        LD A,C
        OR A
        JR NZ,AGAIN
ABSENT: POP BC
        SCF
        RET
'''+s[s.index('LASTID:'):]
s=s[:s.index('        LD DE,0AA38H',s.index('STAMP:'))]+'''        POP AF
        PUSH AF
        LD C,A
        LD B,5
        LD DE,0AA38H
        LD A,(HL)
        LD (BC),A
        LD (DE),A
        INC HL
        INC DE
        INC B
        LD A,(HL)
        LD (BC),A
        LD (DE),A
        INC HL
        INC DE
        INC B
        LD A,(HL)
        LD (BC),A
        LD (DE),A
        INC HL
        INC DE
        LD A,(HL)
        LD (IX+1),A
        LD (DE),A
'''+s[s.index('        POP AF',s.index('STAMP:')):]
p.write_text(s)
edit('gen.py','LD HL,7584','LD HL,7680')
edit('gen.py','LD DE,7585','LD DE,7681')
edit('gen.py','LD BC,319','LD BC,223')
if v=='cp':
 edit('gen.py','0x71b','0x740')
 edit('gen.py','0xf1b','0xf40')
 edit('cp.mac','0F1BH','0F40H')
