; cpmsim physical profiles are supplied by the mapper. No motor controls.
VDCOUNT EQU 16
VDDEC:  JP DECIMAL
VDMASK: LD B,16
        LD DE,0
VDSCAN: PUSH BC
        PUSH DE
        LD A,B
        DEC A
        LD (REQ),A
        CALL FETCH
        POP DE
        POP BC
        LD A,(REQ+1)
        LD HL,VDRV
        CP (HL)
        SCF
        JR Z,VDMATCH
        OR A
VDMATCH:RL E
        RL D
        DJNZ VDSCAN
        RET
VDDETAIL:
        LD A,(VDRV)
        LD (REQ),A
        LD DE,REQ
        LD BC,01B5H
        CALL 5
        OR A
        JP NZ,FAILED
        LD HL,VDFLOP
        CALL PUTS
        LD A,(REQ+2)
        OR A
        RET Z
        LD A,(REQ+3)
        CP 2
        LD HL,VDDOUBLE
        JR Z,VDSIDE
        LD HL,VDSINGLE
VDSIDE: CALL PUTS
        LD A,(REQ+2)
        CALL DECIMAL
        LD A,'T'
        JP PUTC
VDCOLS: DB 'Device description',13,10,0
VDFLOP: DB 'Virtual floppy',0
VDDOUBLE:DB ' DS ',0
VDSINGLE:DB ' SS ',0
