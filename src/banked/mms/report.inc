; Shared transient reporting. Workspace is private while the command runs.
MXREQ EQU 0A000H
MXROWS EQU 0A100H
MXINFO: CALL MMS_DISCOVER
        OR A
        RET NZ
        LD (MXVER),DE
        LD HL,MSINFO*256+MSINLEN
        CALL MXDO
        RET NZ
        LD HL,(MXREQ+MSINVERS)
        LD DE,(MXVER)
        OR A
        SBC HL,DE
        RET Z
        LD A,254
        OR A
        RET
MXDO:   LD (MXREQ),HL
        LD DE,MXREQ
        CALL MMS_CALL
        OR A
        RET
MXVER:  DW 0
MXREPORT:
        CALL MXINFO
        JR Z,MXOK
        CP 255
        LD DE,MXOFF
        JP Z,PRINT
MXFAIL: LD DE,MXERR
        JP PRINT
MXOK:   LD DE,MXON
        CALL PRINT
        LD HL,MXREQ+MSINMANA
        CALL MXNUM
        LD DE,MXFREE
        CALL PRINT
        LD HL,MXREQ+MSINFREE
        CALL MXNUM
        LD DE,MXEOL
        CALL PRINT
; @detail@
        RET
MXOFF:  DB 'MMS unavailable',13,10,'$'
MXERR:  DB 'MMS report failed',13,10,'$'
MXON:   DB 'MMS 1.0 active   Managed bytes $'
MXFREE: DB '   Free bytes $'
MXEOL:  DB 13,10,'$'
; Unsigned little-endian values. Divide a private copy by ten.
MXNUM:  LD BC,4
        JR MXCONV
MXWORD: LD BC,2
        LD DE,0
        LD (MXVAL+2),DE
MXCONV: LD DE,MXVAL
        LDIR
        LD DE,MXEND
MXDIV:  LD B,32
        XOR A
MXBIT:  LD HL,MXVAL
        SLA (HL)
        INC HL
        RL (HL)
        INC HL
        RL (HL)
        INC HL
        RL (HL)
        RLA
        CP 10
        JR C,MXSMALL
        SUB 10
        LD HL,MXVAL
        INC (HL)
MXSMALL:DJNZ MXBIT
        ADD A,48
        DEC DE
        LD (DE),A
        LD HL,(MXVAL)
        LD A,H
        OR L
        LD HL,(MXVAL+2)
        OR H
        OR L
        JR NZ,MXDIV
        JP PRINT
MXVAL:  DS 4,0
        DS 10,0
MXEND:  DB '$'
