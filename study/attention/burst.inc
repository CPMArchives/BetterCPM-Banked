; Challenge the outbound decoder with an application copy of the credit pair.
        LD HL,(1)
        LD DE,9
        ADD HL,DE
        LD (OUTPUT+1),HL
        LD C,30
        CALL OUTPUT
        LD C,43
        CALL OUTPUT
        LD E,65
        LD C,5
        CALL 5
        LD C,35
        CALL OUTPUT
        LD HL,(1)
        LD DE,6
        ADD HL,DE
        LD (KEY+1),HL
        LD HL,DATA
        LD B,200
READ:   PUSH BC
        PUSH HL
KEY:    CALL 0
        POP HL
        POP BC
        CP (HL)
        JR NZ,BAD
        INC HL
        DJNZ READ
        LD DE,OK
        LD C,9
        JP 5
BAD:    LD (GOT),A
        LD A,B
        LD (LEFT),A
        LD A,(HL)
        LD (WANT),A
        LD DE,MSG
        LD C,9
        CALL 5
STOP:   JR STOP
OUTPUT: JP 0
MSG:    DB 'BAD'
LEFT:   DB 0
WANT:   DB 0
GOT:    DB 0,'$'
OK:     DB 'ORDER OK$'
DATA:
