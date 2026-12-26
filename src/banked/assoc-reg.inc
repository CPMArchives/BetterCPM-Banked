; Nine 14-byte slots. Reserved positions 0 and 1 for AS_ZEX and SUB.
; Mode, extension, handler, enabled flag, reserved. Two checksum bytes.
AS_INIT:   LD C,25
        CALL 5
        LD (AS_HOME),A
        LD E,255
        LD C,32
        CALL 5
        LD (AS_AREA),A
        LD E,0
        CALL AS_USER
        LD DE,AS_MAP
        LD C,26
        CALL 5
        LD DE,AS_CFG
        LD C,15
        CALL 5
        INC A
        RET Z
        LD A,1
        LD (AS_EXISTS),A
        LD A,(AS_CFG+15)
        CP 1
        JP NZ,AS_BADCFG
        LD DE,AS_CFG
        LD C,20
        CALL 5
        OR A
        JP NZ,AS_BADCFG
        CALL AS_SUM
        LD HL,(AS_SEAL)
        OR A
        SBC HL,DE
        JP NZ,AS_BADCFG
        RET
AS_SUM:    LD HL,AS_MAP
        LD DE,0B301H
        LD B,126
AS_SUM1:   LD A,(HL)
        ADD A,E
        LD E,A
        ADD A,D
        LD D,A
        INC HL
        DJNZ AS_SUM1
        RET
AS_BACK:   LD A,(AS_AREA)
        LD E,A
AS_USER:   LD C,32
        JP 5
AS_BADCFG: LD DE,AS_BROKEN
AS_REPORT: PUSH DE
        CALL AS_BACK
        POP DE
        LD C,9
        CALL 5
        JP 0
AS_BROKEN: DB 'Association registry error',13,10,'$'
AS_CFG:    DB 1,'ASSOC   CFG'
        DS 24,0
AS_EXISTS: DB 0
AS_AREA:   DB 0
AS_HOME:   DB 0
AS_MAP:    DS 126,0
AS_SEAL:   DW 0
