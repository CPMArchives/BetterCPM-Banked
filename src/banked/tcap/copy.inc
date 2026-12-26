        DS 01BA4H-$,0
        JP CHECKSRC
        JP COPYIN
        JP 058C0H
        JP GET
        JP PUT
        DW WINDOW
CHECKSRC:
        LD DE,0
        JR STREAM
COPYIN: LD DE,IMAGE
STREAM: LD H,A
        LD L,0
        LD B,14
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
; Return fragment
SAVESLOT:
        LD HL,IMAGE
        LD DE,2000H
        LD B,14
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
        DS 058EBH-$,0
; Refuse discovery if either trampoline or the facts were reused.
        CALL 06E3AH
        DEC A
        RET NZ
        LD HL,040H
        LD C,24
        CALL GET
        OR A
        RET NZ
        LD HL,WINDOW
        JP IMAGE+1628
        END
