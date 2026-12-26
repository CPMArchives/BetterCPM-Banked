        LD DE,D_ENTRY-MC_RAW
        OR A
        SBC HL,DE
        JR NZ,DENY
        LD A,1
        RET
WARMTEST:
        CALL STATUS
        OR A
        RET Z
        DEC A
        RET NZ
        JP IMAGE+1516
INSTALL:
        LD A,D
        CP 16
        JR NZ,DENY
        LD A,E
        CP 3
        JR NC,DENY
        LD (TESTMODE),A
        LD HL,ACRC
        CP 1
        JR NZ,CHOSEN
        LD HL,VCRC
CHOSEN: LD (WANT),HL
        LD A,10H
        CALL 01BA4H
        JR NZ,DENY
        LD DE,(WANT)
        OR A
        SBC HL,DE
        JP NZ,DENY
        CALL 01BAAH
        JP NZ,DENY
        LD HL,(MP_MON)
        PUSH HL
        CALL MC_BASE
        LD A,10H
        CALL 01BA7H
        JR NZ,UNDO
        LD DE,(WANT)
        OR A
        SBC HL,DE
        JR NZ,UNDO
        LD A,(TESTMODE)
        CP 2
        JR Z,UNDO
        CALL IMAGE+1519
        OR A
        JR NZ,UNDO
        POP DE
        LD HL,D_ENTRY
        LD (MP_MON),HL
        XOR A
        RET
UNDO:   LD A,20H
        CALL 01BA7H
        POP DE
        JP NZ,DENY
        LD (MP_MON),DE
        JP DENY
TESTMODE: DB 0
WANT:   DW 0
        END
