        LD DE,MXMETA
        CALL PRINT
        LD HL,MXREQ+MSINMETA
        CALL MXNUM
        LD DE,MXPIN
        CALL PRINT
        LD HL,MXREQ+MSINPINN
        CALL MXNUM
        LD DE,MXRES
        CALL PRINT
        LD HL,MXREQ+MSINRESE
        CALL MXNUM
        LD DE,MXPAY
        CALL PRINT
        LD HL,MXREQ+MSINPAYL
        CALL MXNUM
        LD DE,MXEOL
        CALL PRINT
        LD A,(MXMODE)
        OR A
        RET Z
        LD HL,MSMAXAL*256+MSMALEN
        CALL MXDO
        JP NZ,MXFAIL
        LD DE,MXBIG
        CALL PRINT
        LD HL,MXREQ+MSMAMAXI
        CALL MXNUM
        LD HL,MXROWS
        LD (MXREQ+MSOWNBUF),HL
        LD HL,MSINFO*256+MSOWNLEN
        CALL MXDO
        JP NZ,MXFAIL
        LD DE,MXHEAD
        CALL PRINT
        LD HL,MXROWS+MSROWLEN
        LD BC,1
MXROW:  PUSH HL
        PUSH BC
        LD B,MSROWLEN
        XOR A
MXSCAN: OR (HL)
        INC HL
        DJNZ MXSCAN
        POP BC
        POP HL
        JR Z,MXNEXT
        PUSH BC
        PUSH HL
        LD (MXID),BC
        LD HL,MXID
        CALL MXWORD
        POP HL
        PUSH HL
        CALL MXSPACE
        CALL MXWORD
        POP HL
        PUSH HL
        LD DE,MSROWPAY
        ADD HL,DE
        CALL MXSPACE
        CALL MXNUM
        POP HL
        PUSH HL
        LD DE,MSROWHLD
        ADD HL,DE
        CALL MXSPACE
        CALL MXWORD
        POP HL
        PUSH HL
        LD DE,MSROWRES
        ADD HL,DE
        CALL MXSPACE
        CALL MXNUM
        LD DE,MXEOL
        CALL PRINT
        POP HL
        POP BC
MXNEXT: LD DE,MSROWLEN
        ADD HL,DE
        INC C
        BIT 7,C
        JR Z,MXROW
        RET
MXSPACE:PUSH HL
        LD DE,MXSEP
        CALL PRINT
        POP HL
        RET
MXID:   DW 0
MXSEP:  DB '    $'
MXMODE: DB 0
MXKEY:  DB 'MEM DETAIL'
MXMETA: DB 'Metadata $'
MXPIN:  DB '   Pinned $'
MXRES:  DB '   Reserved $'
MXPAY:  DB '   Payload $'
MXBIG:  DB 'MAXALLOC $'
MXHEAD: DB 13,10,'Owner    Objects    Payload bytes    Reservations    Reserved bytes',13,10,'$'
