CSVPAR:
        POP BC
        POP HL
        CALL MONFILE
        JR Z,CSVSYN
        ; Reject a span reaching common memory before erasing the target.
        LD HL,LY_SYS+091H
        LD A,(CCP_SPAGES)
        CP (HL)
        JR NC,CSVSYN
        LD C,19
        CALL BDOS
        LD DE,CCP_FCB
        LD C,22
        CALL BDOS
        INC A
        JR Z,CSVSPACE
        CALL MONDMA
        LD HL,0100H
CSVWRITE:
        LD A,(CCP_SPAGES)
        CP H
        JR C,CSVCLOSE
        PUSH HL
        LD C,128
        CALL MONREAD
        OR A
        JR NZ,CSVFAIL
        LD HL,(MONWIN)
        LD DE,0080H
        LD BC,128
        LDIR
        LD DE,CCP_FCB
        LD C,21
        CALL BDOS
CSVFAIL:
        POP HL
        OR A
        JR NZ,CSVSPACE
        LD DE,128
        ADD HL,DE
        JR CSVWRITE
