; Bank 2 only. The external command path has already imported and uppercased the line.
STACKS: LD DE,EPUSHT
        LD C,5
        CALL CCP_WORD
        JR Z,EPUSH
        LD DE,EPOPT
        LD C,4
        CALL CCP_WORD
        JR Z,EPOP
        LD DE,PUSHT
        LD C,4
        CALL CCP_WORD
        JP Z,PUSHLOC
        LD DE,POPT
        LD C,3
        CALL CCP_WORD
        JP Z,POPLOC
        OR A
        RET
