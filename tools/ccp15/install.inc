        LD HL,FCB+12
        LD B,24
        XOR A
ZERO:   LD (HL),A
        INC HL
        DJNZ ZERO
        LD E,255
        CALL USER
        PUSH AF
        LD E,0
        CALL USER
        CALL FETCH
        PUSH AF
        LD DE,080H
        LD C,26
        CALL 5
        POP BC
        POP AF
        PUSH BC
        LD E,A
        CALL USER
        POP AF
        OR A
        JP NZ,ERROR
        LD HL,0FFFFH
        LD DE,02A0AH
        LD BC,128
        CALL VCRC
        LD A,H
        OR L
        JP NZ,ERROR
        LD HL,(02A0AH)
        LD DE,04342H
        SBC HL,DE
        JP NZ,ERROR
        LD HL,(02A0CH)
        LD DE,00150H
        SBC HL,DE
        JP NZ,ERROR
        LD HL,02A0AH
        LD DE,0298AH
        LD BC,128
        XOR A
        LD (ACTIVE),A
        LDIR
        INC A
        LD (ACTIVE),A
        LD DE,OKMSG
        JP SHOW
USER:   LD C,32
        JP 5
FETCH:  LD DE,FCB
        LD C,15
        CALL 5
        INC A
        JR Z,BAD
        LD HL,(FCB+14)
        LD A,H
        DEC A
        JR NZ,BAD
        LD DE,02A0AH
        LD C,26
        CALL 5
        LD DE,FCB
        LD C,20
        JP 5
BAD:    LD A,1
        RET
