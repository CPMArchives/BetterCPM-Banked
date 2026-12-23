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
NSCAN:  LD HL,UNITS
        LD DE,UNITS+1
        LD BC,63
        LD (HL),0
        LDIR
        LD BC,0F8E0H
        CALL 0FFF0H
        LD A,E
        LD (NSL),A
        LD A,D
        LD (NBOOT),A
        LD BC,0F810H
        CALL 0FFF0H
        LD A,E
        CP 17
        JR C,NMAX
        LD A,16
NMAX:   OR A
        RET Z
        DEC A
        LD (NID),A
        CALL NPROBE
        LD A,(NID)
        JR NMAX
NPROBE: LD C,A
        LD B,017H
        CALL 0FFF0H
        OR A
        RET NZ
        LD A,C
        AND 0F0H
        CP 030H
        RET NZ
        LD A,(NID)
        CALL NPTR
        INC L
        LD (HL),C
        INC L
        LD (HL),E
        INC L
        LD (HL),D
        LD A,(NID)
        LD C,A
        LD B,01AH
        CALL 0FFF0H
        OR C
        RET NZ
        LD A,B
        CP 2
        RET NZ
        LD (NCAP),HL
        LD (NCAP+2),DE
        LD DE,0
        LD HL,0
        CALL NREAD
        RET NZ
        LD HL,(BUF1+510)
        LD DE,0AA55H
        OR A
        SBC HL,DE
        IF MODERN EQ 1
        RET NZ
        LD A,(BUF1+450)
        CP 02EH
        RET NZ
        LD HL,BUF1+454
        LD DE,NPART
        LD B,8
NMBR:   LD A,(DE)
        CP (HL)
        RET NZ
        INC DE
        INC HL
        DJNZ NMBR
        ELSE
        ; A raw classic image without an MBR is admitted only on boot.
        JR Z,NCLASS
        LD A,(BOOTUNIT)
        LD HL,NID
        CP (HL)
        RET NZ
        JR NCOUNT
NCLASS: LD A,(BUF1+450)
        OR A
        RET NZ
        LD A,(NID)
        LD HL,BOOTUNIT
        CP (HL)
        JR Z,NPARTS
        LD A,(BUF1+466)
        CP 6
        RET NZ
NPARTS:
        ENDIF
        ; No other partition may overlap any admitted slice.
        LD HL,BUF1+466
        LD B,3
NOVER:  LD A,(HL)
        OR A
        JR Z,NNEXT
        PUSH HL
        LD DE,4
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,D
        SUB LASTHI
        LD A,(HL)
        SBC A,16
        INC HL
        LD A,(HL)
        SBC A,0
        POP HL
        RET C
NNEXT:  LD DE,16
        ADD HL,DE
        DJNZ NOVER
NCOUNT: LD HL,(NCAP)
        LD DE,(NCAP+2)
        LD BC,PREFIX
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,0
        SBC HL,BC
        EX DE,HL
        RET C
        XOR A
NLOOP:  LD BC,STRIDE
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,0
        SBC HL,BC
        EX DE,HL
        JR C,NLIMIT
        INC A
        CP 64
        JR C,NLOOP
NLIMIT: LD C,A
        LD A,(NID)
        CALL NPTR
        LD (HL),C
        RET
NPART:  DW 2048,0,0,16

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

NREAD:
        LD A,(NID)
        LD C,A
        LD B,012H
        SET 7,D
        CALL 0FFF0H
        OR A
        RET NZ
        LD A,(NID)
        LD C,A
        LD B,013H
        LD A,(USER+1)
        LD D,A
        LD E,1
        LD HL,BUF1
        CALL 0FFF0H
        OR A
        RET NZ
        RET
