FULL:   LD HL,FULLMSG
        JR SAY
EMPTY:  LD HL,EMPTYMSG
        JR SAY
BAD:    LD HL,BADMSG
SAY:    LD A,(HL)
        OR A
        SCF
        RET Z
        INC HL
        PUSH HL
        LD E,A
        LD C,2
        CALL BDOS
        POP HL
        JR SAY
EPUSHT: DB 'E'
PUSHT:  DB 'PUSH'
EPOPT:  DB 'E'
POPT:   DB 'POP'
FULLMSG: DB 'Stack full',13,10,0
EMPTYMSG: DB 'Stack empty',13,10,0
BADMSG: DB 'Stack refused',13,10,0
DEPTH:  DB 0
LEVEL:  DB 0
PLACES: DS 16,0
