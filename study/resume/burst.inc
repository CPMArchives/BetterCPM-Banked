        LD E,65
        LD C,5
        CALL 5
        LD HL,(1)
        LD DE,9
        ADD HL,DE
        LD C,35
        CALL EMIT
        LD HL,(1)
        LD DE,6
        ADD HL,DE
        LD (KEY+1),HL
        LD B,71
READ:   PUSH BC
KEY:    CALL 0
        POP BC
        SUB 32
        CP B
        JP NZ,0
        DJNZ READ
        LD DE,OK
        LD C,9
        JP 5
EMIT:   JP (HL)
OK:     DB 'ORDER OK$'
