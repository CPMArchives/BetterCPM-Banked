; Two durable session snapshots. Copy only validated data on push. Restore all padding on pop.
EPUSH:  CALL CHECK
        LD A,(DEPTH)
        CP 2
        JP NC,FULL
        CALL SLOT
        LD DE,(V_OWNER)
        PUSH HL
        LD HL,(V_END)
        OR A
        SBC HL,DE
        LD B,H
        LD C,L
        LD A,C
        NEG
        POP HL
        PUSH AF
        CALL READAT
        POP AF
        JR Z,SAVEDFRAME
        LD B,A
        XOR A
FILL:   LD (HL),A
        INC HL
        DJNZ FILL
SAVEDFRAME:
        LD HL,DEPTH
        INC (HL)
        SCF
        RET
EPOP:   CALL CHECK
        LD A,(DEPTH)
        OR A
        JP Z,EMPTY
        DEC A
        CALL SLOT
        LD DE,(V_OWNER)
        LD BC,256
        CALL WRITEAT
        LD HL,DEPTH
        DEC (HL)
        SCF
        RET
SLOT:   OR A
        LD HL,FRAME1
        RET Z
        LD HL,FRAME2
        RET
CHECK:  LD A,B
        OR A
        JR NZ,REFUSE
        CALL FRAME
        RET NC
REFUSE: POP HL
        JP BAD
