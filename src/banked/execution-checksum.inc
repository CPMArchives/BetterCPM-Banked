; Owner: execution
; Exports: CHECKSUM
; Imports: COMCRC CRC16 LY_BUF
; Use the source stream as the comparison for the independent GET sweep.
; This permits disk files that were not known when the kernel was linked.
CHECKSUM:
        PUSH HL
        PUSH DE
        PUSH BC
        LD HL,(COMCRC)
        LD DE,LY_BUF
        LD BC,128
        CALL CRC16
        LD (COMCRC),HL
        POP BC
        POP DE
        POP HL
        RET
