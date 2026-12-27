        LD DE,MXTITLE
        CALL PRINT
        LD HL,MXREQ+MSINMANA
        CALL MXSIZE
        LD DE,MXAVAIL
        CALL PRINT
        LD HL,MXREQ+MSINFREE
        CALL MXSIZE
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
        CALL MXSIZE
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
MXMETA: DB 'Bytes: Metadata $'
MXPIN:  DB '   Pinned $'
MXRES:  DB '   Reserved $'
MXPAY:  DB '   Payload $'
MXBIG:  DB 'MAXALLOC  $'
MXHEAD: DB 'Owner    Objects    Payload bytes    Reservations    Reserved bytes',13,10,'$'

; MMS charges in eighths of a KiB. Shift the full INFO value, retaining
; the three fractional bits. The largest supported pool is 8192 KiB.
MXTITLE: DB 'MMS 1.0 active   Extended memory',13,10,'Managed   $'
MXAVAIL: DB 'Free      $'
MXFRAC:  DB '$    .125$.25$ .375$.5$  .625$.75$ .875$'
MXUNIT:  DB ' KiB ($'
        DS 13,0
MXCLOSE: DB ' bytes)',13,10,'$'
MXSIZE: PUSH HL
        LD A,(HL)
        RLCA
        AND 1
        INC HL
        LD C,A
        LD A,(HL)
        AND 3
        ADD A,A
        OR C
        LD C,A
        ADD A,A
        ADD A,A
        ADD A,C
        LD E,A
        LD D,0
        PUSH DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        SRL D
        RR E
        SRL D
        RR E
        LD (MXVAL),DE
        LD HL,0
        LD (MXVAL+2),HL
        CALL MXDEC
        POP DE
        LD HL,MXFRAC
        ADD HL,DE
        EX DE,HL
        CALL PRINT
        LD DE,MXUNIT
        CALL PRINT
        POP HL
        LD BC,4
        LD DE,MXVAL
        LDIR
        CALL MXDIGITS
; Copy backwards from the decimal buffer and group thousands.
        LD HL,MXEND-1
        LD BC,MXCLOSE
        LD A,3
MXGROUP:DEC BC
        PUSH AF
        LD A,(HL)
        LD (BC),A
        OR A
        PUSH HL
        SBC HL,DE
        POP HL
        JR Z,MXDONE
        DEC HL
        POP AF
        DEC A
        JR NZ,MXGROUP
        DEC BC
        LD A,44
        LD (BC),A
        LD A,3
        JR MXGROUP
MXDONE: POP AF
        LD D,B
        LD E,C
        JP PRINT
