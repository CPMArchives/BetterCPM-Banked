; Keep Banked's positive confirmation before an ERA mutation. Echo
; the complete validated selection, including any DU or wildcards.
        PUSH HL
        PUSH BC
        CALL RE_DVALID
        POP BC
        POP HL
        JP C,BC_BDERR
RE_SHOW:
        PUSH HL
        PUSH BC
        LD E,(HL)
        LD C,2
        CALL BDOS
        POP BC
        POP HL
        INC HL
        DJNZ RE_SHOW
        LD DE,BC_ECONF
        CALL BC_PRINT
        LD C,1
        CALL BDOS
        AND 05FH
        CP 'Y'
        JP NZ,BC_DURST
