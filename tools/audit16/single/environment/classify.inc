; After uppercasing, Z selects a variable command. A is its kind and HL/B are the unparsed tail.
CLASSIFY:
        LD HL,CCP_COUNT
        LD BC,1
        CALL GET0
        LD A,(CCP_COUNT)
        OR A
        RET Z
        LD C,A
        CALL GET0
        LD DE,V_KVAR
        LD C,3
        CALL CCP_WORD
        LD A,0
        RET Z
        LD DE,V_KALIAS
        LD C,5
        CALL CCP_WORD
        LD A,128
        RET
