        LD DE,D_ENTRY-MC_RAW
        OR A
        SBC HL,DE
        JP NZ,DENY
        LD A,1
        RET
WARMTEST:
        CALL STATUS
        OR A
        RET Z
        DEC A
        RET NZ
        JP D_RESET
INSTALL: LD A,D
        CP 84
        JR NZ,LOAD
        PUSH DE
        CALL STATUS
        POP DE
        DEC A
        JR NZ,DENY
        LD A,E
        OR A
        JR NZ,ACT
        CALL D_TCAP
        LD HL,(D_DESC+4)
        RET
ACT:    LD BC,050AH
        JP D_TCAP
LOAD:   LD A,D
        CP 16
        JP NZ,DENY
        CALL MC_BASE
        LD HL,01000H
        LD DE,IMAGE
        LD B,RECS
MORE:   PUSH BC
        PUSH DE
        PUSH HL
        LD C,128
        CALL GET
        POP HL
        POP DE
        POP BC
        OR A
        JP NZ,DENY
        PUSH BC
        LD BC,128
        ADD HL,BC
        PUSH HL
        LD HL,WINDOW
        LDIR
        POP HL
        POP BC
        DJNZ MORE
        LD DE,IMAGE
        LD BC,RECS*128
        LD HL,0FFFFH
        CALL TESTCRC
        LD DE,TESTSUM
        OR A
        SBC HL,DE
        JP NZ,DENY
        CALL D_ACTIVATE
        LD HL,D_ENTRY
        LD (MP_MON),HL
        XOR A
        RET
        END
