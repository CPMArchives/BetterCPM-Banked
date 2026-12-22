; A virtual binding owns one normalized 128-byte row in the loader bank.
; The boot geometry at CAT is immutable. The transient supplies VF (DPB)
; for both check and commit. No pointer into transient memory survives.
CACHE   EQU 03100H
; A replacement with the boot ID must also match the native geometry.
NATIVEFMT:
        PUSH HL
        PUSH BC
        LD DE,DPB
        LD B,80
NATCMP: LD A,(DE)
        CP (HL)
        JR NZ,NATEND
        INC HL
        INC DE
        DJNZ NATCMP
NATEND: POP BC
        POP HL
        RET
ROWPTR: LD L,A
        LD H,0
        LD A,7
ROWSHL: ADD HL,HL
        DEC A
        JR NZ,ROWSHL
        RET
CACHED: CALL ROWPTR
        LD DE,CACHE
        ADD HL,DE
        RET
NEWROW: PUSH BC
        PUSH HL
        LD A,(INDEX)
        CALL CACHED
        EX DE,HL
        POP HL
        PUSH DE
        LD BC,128
        LDIR
        POP HL
        POP BC
        RET

; Swap slots with their links, then fix up any private row pointers.
ROWX:   LD A,(INDEX)
        CALL CACHED
        PUSH HL
        LD A,(INFO)
        CALL CACHED
        POP DE
        LD B,128
ROWXL:  LD A,(DE)
        LD C,(HL)
        LD (HL),A
        LD A,C
        LD (DE),A
        INC DE
        INC HL
        DJNZ ROWXL
        LD A,(INDEX)
        CALL ROWFIX
        LD A,(INFO)
ROWFIX: LD C,A
        CALL LETTER
        LD A,(IY+2)
        CP 031H
        RET C
        LD A,C
        CALL CACHED
        LD (IY+1),L
        LD (IY+2),H
        RET

; Sectors 27..30 and 31..34 are loaded into 4000h/4800h before
; ALINIT reuses that area. Each BDM1 map commits its own row set last.
; Check the entire snapshot before replay. Never combine generations.
ROWBASE: DW 0
ROWLOAD:LD A,H
        CP 05CH
        LD DE,04000H
        JR Z,ROWFIRST
        LD DE,04800H
ROWFIRST:
        LD (ROWBASE),DE
        PUSH HL
        LD L,220
        LD A,(HL)
        CP 0DBH
        POP HL
        RET NZ
        PUSH HL
        EX DE,HL
        LD BC,2048
        LD DE,0FFFFH
        CALL CRCROW
        POP HL
        PUSH HL
        LD L,221
        LD A,(HL)
        CP E
        JR NZ,ROWFAIL
        INC HL
        LD A,(HL)
        CP D
ROWFAIL:POP HL
        RET
GETROW: PUSH BC
        LD A,C
        CALL ROWPTR
        LD DE,(ROWBASE)
        ADD HL,DE
        LD DE,DPB
        LD BC,128
        LDIR
        POP BC
        RET

; Normalize the two bootstrap defaults too, before writing the snapshot.
ROWSAVE:LD C,0
ROWCOPY:CALL LETTER
        LD A,(IY+0)
        CP 16
        JR NC,ROWEMPTY
        CALL RECORD
        LD A,C
        LD (INDEX),A
        CALL NEWROW
ROWEMPTY:INC C
        LD A,C
        CP 16
        JR C,ROWCOPY
        LD HL,CACHE
        LD DE,0FFFFH
        LD BC,2048
        CALL CRCROW
        LD A,0DBH
        LD (BUF1+220),A
        LD (BUF1+221),DE
        LD A,(TARGETL)
        PUSH AF
        CP 41
        LD A,27
        JR Z,ROWPUT
        LD A,31
ROWPUT: LD (TARGETL),A
        LD HL,CACHE
ROWSEC: PUSH HL
        LD B,014H
        CALL MAPIO
        POP HL
        JR NZ,ROWERR
        PUSH HL
        LD HL,BUF2
        LD B,013H
        CALL MAPIO
        POP HL
        JR NZ,ROWERR
        LD DE,BUF2
        LD BC,512
ROWCMP: LD A,(DE)
        CPI
        JR NZ,ROWERR
        INC DE
        JP PE,ROWCMP
        LD A,(TARGETL)
        INC A
        LD (TARGETL),A
        LD A,H
        CP 039H
        JR C,ROWSEC
        POP AF
        LD (TARGETL),A
        XOR A
        RET
ROWERR: POP AF
        LD (TARGETL),A
        OR 1
        RET
