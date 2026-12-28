        PUSH DE
        CALL MONDMA
        POP DE
        LD C,9
        JP BDOS
MONDMA: LD DE,0080H
        LD C,26
        JP BDOS
; HL source, DE application address, C bytes. Return NZ on refusal.
MONPUT: PUSH DE
        PUSH BC
        LD B,0
        LD DE,(MONWIN)
        LDIR
        POP BC
        POP HL
        PUSH HL
        CALL MONWRITE
        POP HL
        LD DE,128
        ADD HL,DE
        OR A
        RET
MONBYTE:
        PUSH BC
        PUSH HL
        LD C,1
        CALL MONREAD
        OR A
        LD HL,(MONWIN)
        LD A,(HL)
        POP HL
        POP BC
        RET Z
        ; The gate refuses common memory. Never fall back to reading a
        ; private bank byte if it rejects an application address.
        LD A,(LY_SYS+091H)
        DEC A
        CP H
        SBC A,A
        RET NC
        LD A,(HL)
        RET
; The shared parser fills the name only. Repeated GETs must not
; inherit CR, extents or allocation bytes from the previous open.
MONFILE:
        LD DE,CCP_FCB
        CALL CCP_PFCB
        LD HL,CCP_FCB+1
        LD A,(HL)
        CP ' '
        RET Z
        LD B,11
MONNAME:
        LD A,(HL)
        CP '?'
        RET Z
        INC HL
        DJNZ MONNAME
        LD B,24
        XOR A
MONZERO:
        LD (HL),A
        INC HL
        DJNZ MONZERO
        LD DE,CCP_FCB
        INC A
        RET
