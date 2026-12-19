; Report whole KiB from the actual transient boundary, excluding page zero.
BKTPA:  LD DE,BKTITLE
        LD C,9
        CALL 5
        LD HL,(6)
        DEC H
        LD A,H
        SRL A
        SRL A
        LD E,'0'
BKTENS: CP 10
        JR C,BKONES
        SUB 10
        INC E
        JR BKTENS
BKONES: PUSH AF
        LD C,2
        CALL 5
        POP AF
        ADD A,'0'
        LD E,A
        LD C,2
        CALL 5
        LD DE,BKEND
        LD C,9
        JP 5
BKTITLE: DB 13,10,'TPA available: $'
BKEND:  DB 'K',13,10,'$'
