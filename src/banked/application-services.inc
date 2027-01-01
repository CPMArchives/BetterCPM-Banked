; Owner: application
; Exports: PRIVATE LOGIN USERPRINT PRINTRET
; Imports: GET LOCALLOOK MONCALL ROUTECHECK UB_ENTRY UB_LISTE WINDOW
; Bank 0 private BDOS extensions. The CCP's NDR lookup operates on a
; private request. The bank 1 service path retains its separate grant.
PRIVATE:
        LD A,C
        CP 182
        JP Z,LOCALLOOK
        CP 178
        JR Z,CURSOR
        CP 179
        JR NZ,UNKNOWN
        LD A,(UB_LISTE)
        CPL
        LD (UB_LISTE),A
        RET
CURSOR: LD C,E
        LD A,3
        JP MONCALL
UNKNOWN:
        LD A,0FFH
        RET
LOGIN:  LD A,C
; @native@
        JP ROUTECHECK
; @reference@
        CP 1                       ; only B is a filesystem drive
        RET
; @end-drives@

; Read one application byte at a time across CALL 5. GET checks the
; span before mapping. A missing terminator cannot read the gateway.
USERPRINT:
        EX DE,HL
NEXT:   PUSH HL
        LD C,1
        CALL GET
        POP HL
        OR A
        JR NZ,PRINTRET
        LD A,(WINDOW)
        CP '$'
        JR NZ,EMIT
        XOR A
        JR PRINTRET
EMIT:
        PUSH HL
        LD E,A
        LD C,2
        CALL UB_ENTRY
        POP HL
        INC HL
        JR NEXT
PRINTRET:
        LD L,A
        LD H,0
        LD B,H
        RET
