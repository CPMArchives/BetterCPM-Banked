; Owner: application
; Exports: USERLINE LOCALLOOK
; Imports: FAIL GATE GET LOCALCALL PRINTRET PUT RR_ENTRY S0 WINDOW XS_LINE
; Function 10. Validate the whole advertised capacity before waiting for
; a key. Private BDOS owns the edit buffer until it returns normally.
LINEBUF EQU 05000H-257
USERLINE:
        LD (LINEADDR),DE
        EX DE,HL
        LD C,1
        CALL GET
        OR A
        JR NZ,LINEBAD
        LD HL,GATE-2
        LD DE,(LINEADDR)
        OR A
        SBC HL,DE
        JR C,LINEBAD
        LD A,(WINDOW)
        LD (LINEBUF),A
        LD E,A
        LD D,0
        SBC HL,DE
        JR C,LINEBAD
        LD DE,LINEBUF
        LD C,10
        CALL XS_LINE
        ; Publish only the count and returned text. The largest result
        ; is 256 bytes, exactly two passes through the 128-byte window.
        LD HL,LINEBUF+1
        LD A,(HL)
        CP 128
        JR C,LASTPART
        LD C,128
        CALL LINEPUT
        LD HL,(LINEADDR)
        LD DE,128
        ADD HL,DE
        LD (LINEADDR),HL
        LD HL,LINEBUF+129
        LD A,(LINEBUF+1)
        SUB 128
LASTPART:
        INC A
        LD C,A
        CALL LINEPUT
        XOR A
        JP PRINTRET
LINEPUT:
        LD B,0
        PUSH BC
        LD DE,WINDOW
        LDIR
        POP BC
        LD HL,(LINEADDR)
        INC HL                    ; skip the maximum byte
        CALL PUT
        OR A
        JP NZ,FAIL                ; preflight guarantees a valid span
        RET
LINEBAD:
        LD A,0FFH
        JP PRINTRET
LINEADDR: DW 0
LOCALLOOK:
        CALL RR_ENTRY
        OR A
        RET NZ
        LD DE,S0
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD HL,LOCALCALL
        XOR A
        RET
