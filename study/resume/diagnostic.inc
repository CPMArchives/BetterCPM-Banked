        LD HL,(1)
        LD DE,12
        ADD HL,DE
        LD (PRINT+1),HL
        LD DE,30
        ADD HL,DE
        LD (STATUS+1),HL
        LD HL,(1)
        LD DE,6
        ADD HL,DE
        LD (KEY+1),HL
        LD E,'F'
        LD C,5
        CALL 5
        CALL STATUS
        CP 255
        JP NZ,FAIL
        LD C,'B'
        CALL PRINT
        LD E,'D'
        LD C,5
        CALL 5
        LD E,20
        CALL REQUEST
        CP {accepted}
        JP NZ,FAIL
        LD E,21
        CALL REQUEST
        CP 1
        JP NZ,FAIL
        LD DE,EDIT
        LD C,9
        CALL 5
        CALL KEY
        CP 29
        JP NZ,FAIL
        CALL KEY
        CP 'R'
        JP NZ,FAIL
        CALL KEY
        CP 29
        JP NZ,FAIL
        CALL KEY
        CP 'S'
        JP NZ,FAIL
        LD E,'X'
        LD C,5
        CALL 5
        LD E,21
        CALL REQUEST
        CP 1
        JP NZ,FAIL
{restore}
        LD DE,ARM
        LD C,9
        CALL 5
{resume}
        LD C,'Z'
        CALL PRINT
        LD E,20
        CALL REQUEST
        CP {total}
        JP NZ,FAIL
        LD E,22
        CALL REQUEST
        CP 'Z'
        JP NZ,FAIL
        LD DE,GOOD
        JR SAY
FAIL:   LD DE,BAD
SAY:    LD C,9
        JP 5
REQUEST: LD D,091H
        LD BC,045B5H
        CALL 5
        OR A
        JP NZ,FAIL
        LD A,L
        RET
PRINT:  JP 0
STATUS: JP 0
KEY:    JP 0
EDIT:   DB 'EDITING$'
ARM:    DB 'ARMED$'
GOOD:   DB ' CONTINUED$'
BAD:    DB ' FAILED$'
