; Drive/user pairs use BDOS. Consume a frame only after a successful selection.
PUSHLOC:LD A,B
        OR A
        JR NZ,BAD
        LD A,(LEVEL)
        CP 8
        JR NC,FULL
        LD C,25
        CALL BDOS
        PUSH AF
        LD E,255
        LD C,32
        CALL BDOS
        PUSH AF
        LD A,(LEVEL)
        CALL LOCATION
        POP AF
        LD (HL),A
        INC HL
        POP AF
        LD (HL),A
        LD HL,LEVEL
        INC (HL)
        SCF
        RET
POPLOC: LD A,B
        OR A
        JR NZ,BAD
        LD A,(LEVEL)
        OR A
        JR Z,EMPTY
        DEC A
        CALL LOCATION
        LD D,(HL)
        INC HL
        LD E,(HL)
        PUSH DE
        LD C,14
        CALL BDOS
        POP DE
        INC A
        JR Z,BAD
        LD E,D
        LD C,32
        CALL BDOS
        LD HL,LEVEL
        DEC (HL)
        SCF
        RET
LOCATION: ADD A,A
        LD E,A
        LD D,0
        LD HL,PLACES
        ADD HL,DE
        RET
