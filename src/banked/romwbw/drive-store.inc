; Sectors 41 and 42 of the bootstrap slice are the final two sectors
; already fetched by the loader. Consume before FAT maps reuse 5C00h.
; BDM1, sequence modulo 256, 16 rows of 4 device bytes and a link
; (slot, eight-byte FDF ID). CRC16-CCITT covers bytes 0..509.
BUF1    EQU 07900H
BUF2    EQU 07B00H
BOOTBASE: DW 0,0
BOOTUNIT: DB 0
TARGETL: DB 41
SEQNO:  DB 0
MAGIC:  DB 'BDM1'
RESTORE: LD HL,05C00H
        CALL VALIDMAP
        JR NZ,TRYLAST
        LD HL,05E00H
        CALL VALIDMAP
        JR NZ,FIRSTMAP
        LD A,(05C04H)
        INC A
        LD HL,05E04H
        CP (HL)
        JR Z,LASTMAP
FIRSTMAP: LD HL,05C00H
        CALL REPLAY
        RET Z
TRYLAST: LD HL,05E00H
        CALL VALIDMAP
        JP NZ,DEFAULTS
        LD HL,05E00H
        CALL REPLAY
        RET Z
        JP DEFAULTS
LASTMAP: LD HL,05E00H
        CALL REPLAY
        RET Z
        LD HL,05C00H
        CALL REPLAY
        RET Z
        JP DEFAULTS
VALIDMAP: PUSH HL
        LD DE,MAGIC
        LD B,4
SIGLP:  LD A,(DE)
        CP (HL)
        JR NZ,SIGBAD
        INC HL
        INC DE
        DJNZ SIGLP
        POP HL
        CALL MAPCRC
        LD A,E
        CP (HL)
        RET NZ
        INC HL
        LD A,D
        CP (HL)
        RET
SIGBAD: POP HL
        RET
MAPCRC: LD DE,0FFFFH
        LD BC,510
CRCROW: LD A,(HL)
        XOR D
        LD D,A
        PUSH BC
        LD B,8
CRCBIT: SLA E
        RL D
        JR NC,CRCNEXT
        LD A,D
        XOR 010H
        LD D,A
        LD A,E
        XOR 021H
        LD E,A
CRCNEXT:DJNZ CRCBIT
        POP BC
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,CRCROW
        RET
; Start from empty devices, so reordered native slices never collide
; with defaults. Run the same device and format checks as live edits.
REPLAY: CALL ROWLOAD
        RET NZ
        PUSH HL
        CALL CLEARALL
        POP HL
        PUSH HL
        LD DE,5
        ADD HL,DE
        LD B,12
        CALL PASS
        POP HL
        RET NZ
        PUSH HL
        LD DE,5
        ADD HL,DE
        LD B,6
        CALL PASS
        POP HL
        RET NZ
        LD A,H
        CP 05CH
        LD A,42
        JR Z,CHOSEN
        DEC A
CHOSEN: LD (TARGETL),A
        LD L,4
        LD A,(HL)
        LD (SEQNO),A
        XOR A
        RET
PASS:   LD C,0
ROWLP:  PUSH HL
        PUSH BC
        CALL ROW
        POP BC
        POP HL
        RET NZ
        LD DE,13
        ADD HL,DE
        INC C
        LD A,C
        CP 16
        JR NZ,ROWLP
        RET
ROW:    LD A,B
        CP 6
        JR Z,READLINK
        PUSH BC
        LD DE,INFO
        LDI
        LDI
        INC DE
        LDI
        LDI
        POP BC
        JP DEVROW
READLINK:
        LD DE,4
        ADD HL,DE
        LD A,(HL)
        LD (INFO+10),A
        INC HL
        INC A
        JR NZ,BOUNDROW
        LD A,C
        OR A
        JR Z,BADROW
        XOR A
        RET
BOUNDROW: DEC A
        CP 16
        JR NC,BADROW
        LD A,C
        OR A
        JR NZ,NONBOOT
        LD A,(INFO+10)
        OR A
        JR NZ,BADROW
        LD DE,CAT
        LD B,8
BOOTID: LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DJNZ BOOTID
        XOR A
        LD (LINKS),A
        LD HL,CAT
        LD (LINKS+1),HL
        RET
NONBOOT: PUSH HL
        CALL GETROW
        POP HL
        LD A,1
        LD (INFO),A
        PUSH BC
        LD DE,INFO+2
        LD BC,8
        LDIR
        POP BC
        JR RUNROW
DEVROW: LD A,C
        OR A
        JR NZ,RUNROW
        LD A,(INFO)
        CP 2
        RET NZ
        IF COMBO EQ 1
        ; A moved system must never replay the old boot location.
        LD A,(NSL)
        LD (INFO+1),A
        LD A,(BOOTUNIT)
        LD (INFO+3),A
        ELSE
        LD A,(INFO+1)
        OR A
        RET NZ
        ENDIF
RUNROW: CALL ACTION
        LD A,C
        OR A
        RET
BADROW: OR 1
        RET
; Refuse transient swaps that would leave the distribution without A0.
WRMAP:  LD A,(LINKS)
        OR A
        JP NZ,MAPLOCK
        LD HL,BUF1
        LD DE,BUF1+1
        LD BC,511
        LD (HL),0
        LDIR
        LD HL,MAGIC
        LD DE,BUF1
        LD BC,4
        LDIR
        LD A,(SEQNO)
        INC A
        LD (DE),A
        INC DE
        LD C,0
WRROW:  CALL SLOT
        CALL LETTER
        LD A,(IX+0)
        LD (DE),A
        INC DE
        LD A,(IX+1)
        LD (DE),A
        INC DE
        LD A,(IX+3)
        LD (DE),A
        INC DE
        LD A,(IX+4)
        LD (DE),A
        INC DE
        LD A,(IY+0)
        LD (DE),A
        INC DE
        PUSH BC
        LD BC,8
        CP 255
        JR Z,SKIPID
        CALL RECORD
        LDIR
        JR NEXTROW
SKIPID: EX DE,HL
        ADD HL,BC
        EX DE,HL
NEXTROW:POP BC
        INC C
        LD A,C
        CP 16
        JR NZ,WRROW
        CALL ROWSAVE
        JP NZ,FAIL
        LD HL,BUF1
        CALL MAPCRC
        LD (HL),E
        INC HL
        LD (HL),D
        LD HL,BUF1
        LD B,014H
        CALL MAPIO
        JP NZ,FAIL
        LD HL,BUF2
        LD B,013H
        CALL MAPIO
        JP NZ,FAIL
        LD HL,BUF1
        LD DE,BUF2
        LD BC,512
VERIFYM:LD A,(DE)
        CPI
        JP NZ,FAIL
        INC DE
        JP PE,VERIFYM
        LD A,(TARGETL)
        XOR 3
        LD (TARGETL),A
        LD HL,SEQNO
        INC (HL)
        JP OK
MAPLOCK:LD C,4
        RET
MAPIO:  PUSH HL
        PUSH BC
        LD HL,(BOOTBASE)
        LD DE,(BOOTBASE+2)
        LD A,(TARGETL)
        LD L,A
        SET 7,D
        LD A,(BOOTUNIT)
        LD C,A
        LD B,012H
        CALL 0FFF0H
        POP BC
        POP HL
        OR A
        RET NZ
        LD A,(BOOTUNIT)
        LD C,A
        LD A,(USER+1)
        LD D,A
        LD E,1
        CALL 0FFF0H
        OR A
        RET
