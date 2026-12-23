; Installer profile. At cold boot cache up to 16 HBIOS units in loader
; scratch above BUF2. Each entry has slice count, attribute, device, type.
; A secondary disk must have the same standard layout as the boot disk.
UNITS   EQU 07D00H
NBOOT   EQU UNITS+64
NSL     EQU UNITS+65
NID     EQU UNITS+66
NCAP    EQU UNITS+68
NQUERY: LD HL,UNITS
        LD DE,09600H
        LD BC,66
        LDIR
        LD HL,CAT
        LD BC,8
        LDIR
        LD HL,CAT
        LD DE,09700H
        LD BC,128
        LDIR
        LD HL,RAMCAT
        LD BC,128
        LDIR
        LD HL,ROMCAT
        LD BC,128
        LDIR
        JP OK
ROMCAT: DS 128,0
; Only expose the verified RCZ80_std MD1 layout. No initialization.
ROMPROBE:
        LD BC,01701H
        CALL 0FFF0H
        OR D
        RET NZ
        DEC E
        RET NZ
        LD A,C
        CP 014H
        RET NZ
        LD BC,01A01H
        CALL 0FFF0H
        OR D
        OR E
        OR L
        OR C
        RET NZ
        LD A,B
        CP 2
        RET NZ
        LD A,H
        CP 3
        RET NZ
        LD (ROMOK),A
        RET
NPTR:   ADD A,A
        ADD A,A
        LD H,07DH
        LD L,A
        RET
; Select a real slice. Slot zero is always the protected bootstrap.
NVALID: LD A,B
        CP 11
        JR NC,NDEV
        LD A,(INFO+11)
        JR NUNIT
NDEV:   LD A,(INFO+3)
NUNIT:  CP 16
        JP NC,NFAIL
        LD (NID),A
        CALL NPTR
        LD A,(INFO+1)
        CP (HL)
        JP NC,NFAIL
        RET
NFAIL:  POP HL
        JP BADSL
NDEFAULT:
        LD A,(BOOTUNIT)
        LD (IX+3),A
        LD A,C
        OR A
        JR NZ,NEXTRA
        LD A,(NSL)
        LD (IX+1),A
        RET
; Probe the other bootable slices in the first eight positions. Leave
; non-system/data slices available for explicit assignment by the user.
NEXTRA: LD A,C
        IF ENGINE EQ 1
        ; Preserve the classic 16-slice test disk and D/E image slots.
        CP 3
        JR Z,NEMPTY
        CP 4
        JR Z,NEMPTY
        PUSH HL
        LD A,(BOOTUNIT)
        CALL NPTR
        LD A,C
        CP (HL)
        POP HL
        JR NC,NEMPTY
        LD A,(NSL)
        CP C
        RET NZ
        JR NEMPTY
        ELSE
        SUB 3
        CP 7
        JR NC,NEMPTY
        LD D,A
        LD A,(NSL)
        CP D
        JR C,NSKIP
        JR NZ,NSAME
NSKIP:  INC D
NSAME:  LD (IX+1),D
        PUSH BC
        PUSH HL
        PUSH IX
        PUSH IY
        CALL NSIGN
        POP IY
        POP IX
        POP HL
        POP BC
        RET Z
        ENDIF
NEMPTY: LD A,C
        CP 3
        JR Z,NFLOP
        CP 4
        JR Z,NFLOP
        LD (IX+0),6
        LD (IX+2),0
        RET

NFLOP:  LD (IX+0),5
        LD (IX+2),0
        LD (IX+3),3
        LD (IX+4),80
        LD HL,CAT+128
        RET
NSIGN:  LD A,(BOOTUNIT)
        LD (NID),A
        CALL NPTR
        LD A,(IX+1)
        CP (HL)
        JR NC,NNOSIG
        LD HL,2
        CALL NADDR
        CALL NREAD
        RET NZ
        LD HL,(BUF1+384)
        LD DE,0A55AH
        OR A
        SBC HL,DE
        RET
NNOSIG: OR 1
        RET
; The loader validates the complete range before admission. Keep all
; offsets relative to the selected slice, including slices below A:.
SLICE:  LD HL,(PARAM)
        LD A,H
        IF MODERN EQ 1
        CP 64
        JP NC,FAIL
        OR A
        JR NZ,NABOVE
        LD A,L
        CP 32
        JP C,FAIL
        JR NADDR
NABOVE: CP 1
        JR NZ,NADDR
        LD A,(IY+0)
        OR A
        JP Z,FAIL
        ELSE
        OR A
        JP Z,FAIL
        CP 65
        JP NC,FAIL
        ENDIF
NADDR:  LD DE,PREFIX
        ADD HL,DE
        LD DE,0
        LD A,(IX+1)
        LD BC,STRIDE
        OR A
        JR Z,NRESULT
NADD:   ADD HL,BC
        JR NC,NINC
        INC DE
NINC:   DEC A
        JR NZ,NADD
NRESULT:LD B,(IX+3)
        LD C,5
        RET
