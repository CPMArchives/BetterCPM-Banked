; Bank 2 only. The external command path has already imported and uppercased the line.
        LD DE,EPUSHT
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
EPUSH:  CALL CHECK
        LD A,(DEPTH)
        CP 2
        JP NC,FULL
        CALL SLOT
        EX DE,HL
        LD HL,(V_OWNER)
        LD BC,256
        LDIR
        LD HL,DEPTH
        INC (HL)
        SCF
        RET
EPOP:   CALL CHECK
        LD A,(DEPTH)
        OR A
        JP Z,EMPTY
        DEC A
        CALL SLOT
        LD DE,(V_OWNER)
        LD BC,256
        LDIR
        CALL WRITEPD
        LD HL,DEPTH
        DEC (HL)
        SCF
        RET
SLOT:   OR A
        LD HL,03990H
        RET Z
        LD HL,03DF6H
        RET
CHECK:  LD A,B
        OR A
        JR NZ,REFUSE
        CALL IMPORT
        CALL V_READY
        JR C,REFUSE
        LD HL,(V_CAP)
        DEC H
        LD A,H
        OR L
        RET Z
REFUSE: POP HL
        JP BAD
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
