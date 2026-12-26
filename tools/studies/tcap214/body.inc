        LD HL,WORK
        LD A,E
        OR A
        JR Z,FACT
        CP 1
        JR Z,HOME
        CP 27
        JR Z,ESC
        LD A,(HL)
        LD (HL),0
        OR A
        JR Z,TEXT
        LD A,E
        CP 'H'
        JR NZ,BAD
HOME:   LD (HL),0
        LD HL,0100H
        JR OK
ESC:    LD (HL),1
        LD HL,0200H
        JR OK
TEXT:   LD L,E
        LD H,0
        JR OK
BAD:    LD HL,0FFFFH
        JR OK
FACT:   LD HL,01850H
OK:     XOR A
        RET
