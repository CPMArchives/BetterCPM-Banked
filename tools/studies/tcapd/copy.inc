        DS 01BA4H-$,0
        JP CHECKSRC
        JP COPYIN
        JP SAVESLOT
CHECKSRC:
        LD DE,0
        JR STREAM
COPYIN: LD DE,IMAGE
STREAM: LD H,A
        LD L,0
        LD B,12
        LD IX,0FFFFH
MORE:   PUSH BC
        PUSH DE
        PUSH HL
        LD C,128
        CALL GET
        POP HL
        POP DE
        OR A
        JR NZ,IOERR
        LD BC,128
        ADD HL,BC
        PUSH HL
        LD HL,WINDOW
        LD A,D
        OR A
        JR Z,NOCOPY
        LDIR
NOCOPY: PUSH DE
        PUSH IX
        POP HL
        LD DE,WINDOW
        LD BC,128
        CALL TESTCRC
        PUSH HL
        POP IX
        POP DE
        POP HL
        POP BC
        DJNZ MORE
        PUSH IX
        POP HL
        XOR A
        RET
SAVESLOT:
        LD HL,IMAGE
        LD DE,2000H
        LD B,12
        JP 058C0H
; Return fragment
SAVEONE:PUSH BC
        PUSH DE
        LD DE,WINDOW
        LD BC,128
        LDIR
        POP DE
        PUSH HL
        EX DE,HL
        PUSH HL
        LD C,128
        CALL PUT
        POP HL
        POP DE
        OR A
        JR NZ,IOERR
        LD BC,128
        ADD HL,BC
        EX DE,HL
        POP BC
        DJNZ SAVEONE
        RET
IOERR:  POP BC
        RET
        DS 058E4H-$,0
TERMDESC:
        DW 07408H,TERMDESC+8
        DB 2,0
        DW 8
        DB 'TCAP',127,0
        DW TERMGATE-TERMDESC,0
        DB 'MCON',127,0
        DW TERMGATE-TERMDESC,0
        END
