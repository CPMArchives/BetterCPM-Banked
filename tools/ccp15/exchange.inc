; A=operation. IX addresses normalized candidate. Carry returns a final result.
        LD B,A
        LD A,(IX+0)
        CP ' '
        JR Z,BAD
        LD A,(03ACFH)
        CP 040H
        JR NC,BAD
        LD A,B
        CP 3
        JR Z,SWAP
        JR NC,BAD
        OR A
        RET
SWAP:   LD A,(03ACFH)
        OR A
        JR NZ,BAD
        LD A,(IX-2)
        LD C,A
        LD A,(04FDFH)
        CP C
        JR C,BAD
        JR Z,BAD
        LD B,A
        LD HL,04FE0H
SCAN:   PUSH BC
        PUSH HL
        PUSH IX
        POP DE
        LD B,8
MATCH:  LD A,(DE)
        CP (HL)
        JR NZ,DIFF
        INC HL
        INC DE
        DJNZ MATCH
        POP HL
        POP BC
        JR BAD
DIFF:   POP HL
        LD DE,8
        ADD HL,DE
        POP BC
        DJNZ SCAN
        LD A,C
        ADD A,A
        ADD A,A
        ADD A,A
        ADD A,0E0H
        LD H,04FH
        LD L,A
        PUSH HL
        LD DE,03AB0H
        LD BC,8
        LDIR
        LD A,(IX-2)
        OR 040H
        LD (03ACFH),A
        POP DE
        PUSH IX
        POP HL
        LD BC,8
        LDIR
        XOR A
        SCF
        RET
BAD:    LD A,255
        SCF
        RET
