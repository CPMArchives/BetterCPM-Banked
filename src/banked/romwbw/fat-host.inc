; Operation 29 probes one HBIOS unit. Only publish the unit after the
; entire volume fits. Operations 1,21 and INSTALL use relative sectors.
HBUF    EQU 09200H
HUNIT:  DB 255
; Probe scratch between native inventory and per-device contexts.
HTRY    EQU 07D48H
; HATTR through HROOT are copied to 9008h for both FAT transients.
HATTR   EQU HTRY+1
HID     EQU HATTR+1
HTYPE   EQU HID+1
HRES    EQU HTYPE+1
HSPC    EQU HRES+2
HFAT    EQU HSPC+1
HDATA   EQU HFAT+4
HLIMIT  EQU HDATA+4
HROOT   EQU HLIMIT+4
HBASE   EQU HROOT+4
HTOTAL  EQU HBASE+4
HCAP    EQU HTOTAL+4
HEND    EQU HCAP+4
HPARTID EQU HEND+4
HNATIVE EQU HPARTID+1
HPROBE: LD A,255
        LD (HUNIT),A
        IF COMBO EQ 0
        ; Without a native slice inventory there is no safe boot boundary.
        LD A,(BOOTUNIT)
        CP C
        JP Z,FAIL
        ENDIF
        LD A,C
        LD (HTRY),A
        LD BC,0F810H
        CALL 0FFF0H
        OR A
        JP NZ,FAIL
        LD A,(HTRY)
        CP E
        JP NC,FAIL
        LD C,A
        LD B,017H
        CALL 0FFF0H
        OR A
        JP NZ,FAIL
        LD (HID),DE
        LD A,C
        LD (HATTR),A
        AND 0F0H
        CP 030H
        JP NZ,FAIL
        LD A,(HTRY)
        LD C,A
        LD B,01AH
        CALL 0FFF0H
        OR A
        JP NZ,FAIL
        LD A,B
        CP 2
        JP NZ,FAIL
        LD A,C
        OR A
        JP NZ,FAIL
        LD A,H
        OR L
        OR D
        OR E
        JP Z,FAIL
        LD (HCAP),HL
        LD (HCAP+2),DE
        LD HL,0
        LD DE,0
        LD (HBASE),HL
        LD (HBASE+2),DE
        XOR A
        LD (HPARTID),A
        CALL HBOOT
        IF COMBO EQ 1
        ; Never interpret a native disk's sector zero as a FAT BPB.
        ; NSCAN admitted the layout only after checking its MBR and
        ; every partition against the full 64-slice address range.
        XOR A
        LD (HNATIVE),A
        LD A,(HTRY)
        LD HL,BOOTUNIT
        CP (HL)
        JR NZ,HOTHER
        CP 16
        JP NC,FAIL
        LD HL,NBOOT
        CP (HL)
        JP NZ,FAIL
        LD A,(NSL)
        CP 64
        JP NC,FAIL
        LD A,(HTRY)
        CALL NPTR
        JR HNAT
HOTHER: CP 16
        JR NC,HPLAIN
        CALL NPTR
        LD A,(HL)
        OR A
        JR Z,HPLAIN
HNAT:   LD A,(HL)
        CP 64
        JP NZ,FAIL
        LD (HNATIVE),A
        LD IX,HBUF+462
        LD B,3
        JR HSCANMBR
HPLAIN:
        ENDIF
        LD HL,(HBUF+11)
        LD DE,512
        OR A
        SBC HL,DE
        JR NZ,HMBR
        LD A,(HBUF)
        OR 2
        CP 0EBH
        JP Z,HBPB
HMBR:   LD IX,HBUF+446
        LD B,4
; Preserve FAT32 selection when a Combo table also reserves a FAT16
; slot. Remember the first FAT16 entry (all four entries in page 93h).
HSCANMBR:LD C,0
HENTRY: LD A,(IX+4)
        CP 11
        JR Z,HPART
        CP 12
        JR Z,HPART
        CP 4
        JR Z,HKEEP
        CP 6
        JR Z,HKEEP
        CP 14
        JR NZ,HSKIP
HKEEP:  LD A,C
        OR A
        JR NZ,HSKIP
        PUSH IX
        POP HL
        LD C,L
HSKIP:  LD DE,16
        ADD IX,DE
        DJNZ HENTRY
        LD A,C
        OR A
        JP Z,FAIL
        LD B,093H
        PUSH BC
        POP IX
        LD A,(IX+4)
HPART:  LD (HPARTID),A
        LD L,(IX+8)
        LD H,(IX+9)
        LD E,(IX+10)
        LD D,(IX+11)
        BIT 7,D
        JP NZ,FAIL
        LD A,H
        OR D
        OR L
        OR E
        JP Z,FAIL
        LD (HBASE),HL
        LD (HBASE+2),DE
        LD C,(IX+12)
        LD B,(IX+13)
        ADD HL,BC
        EX DE,HL
        LD C,(IX+14)
        LD B,(IX+15)
        ADC HL,BC
        JP C,FAIL
        EX DE,HL
        CALL HFITS
        IF COMBO EQ 1
        LD A,(HNATIVE)
        OR A
        CALL NZ,HGUARD
        ENDIF
        ; Use the partition length as the next, tighter sector limit.
        PUSH IX
        POP HL
        LD DE,12
        ADD HL,DE
        LD DE,HCAP
        LD BC,4
        LDIR
        LD HL,(HBASE)
        LD DE,(HBASE+2)
        CALL HBOOT
        JP HBPB
HFORMAT:
        ; 04/06/0E require FAT16, 0B/0C FAT32. On unpartitioned
        ; media select by FATSz16, then check the actual cluster count.
        LD HL,(HBUF+22)
        LD A,H
        OR L
        LD A,(HPARTID)
        JR Z,HB32
        SUB 11
        CP 2
        JP C,FAIL
        LD HL,(HBUF+17)
        LD A,L
        AND 15
        JP NZ,FAIL
        LD B,4
HRSHIFT:SRL H
        RR L
        DJNZ HRSHIFT
        LD A,H
        OR L
        JP Z,FAIL
        ; The high word FFFF marks a fixed root. Low word = sectors.
        LD (HROOT),HL
        LD HL,0FFFFH
        LD (HROOT+2),HL
        LD HL,(HBUF+19)
        LD DE,0
        LD A,H
        OR L
        JR Z,HTOT32
        JR HTOT
HB32:   OR A
        JR Z,HP32
        SUB 11
        CP 2
        JP NC,FAIL
HP32:   LD HL,(HBUF+17)
        LD DE,(HBUF+19)
        LD A,H
        OR L
        OR D
        OR E
        LD HL,(HBUF+40)
        OR H
        OR L
        LD HL,(HBUF+42)
        OR H
        OR L
        JP NZ,FAIL
        LD (HROOT+3),A
HTOT32: LD HL,(HBUF+32)
        LD DE,(HBUF+34)
HTOT:
        LD (HTOTAL),HL
        LD (HTOTAL+2),DE
        CALL HFITS
        CALL HABS
        LD HL,(HBUF+14)
        LD (HRES),HL
        LD A,(HROOT+3)
        OR A
        JR Z,HRS32
        LD A,H
        OR L
        JP Z,FAIL
        LD HL,(HBUF+22)
        LD DE,0
        JR HFSIZE
HRS32:  LD A,H
        OR A
        JR NZ,HRS
        LD A,L
        CP 8
        JP C,FAIL
HRS:
        LD HL,(HBUF+36)
        LD DE,(HBUF+38)
        LD A,D
        CP 040H
        JP NC,FAIL
HFSIZE: LD (HFAT),HL
        LD (HFAT+2),DE
        ADD HL,HL
        RL E
        RL D
        LD BC,(HRES)
        ADD HL,BC
        JR NC,HDSTART
        INC DE
HDSTART:LD A,(HROOT+3)
        OR A
        JR Z,HDS
        LD BC,(HROOT)
        ADD HL,BC
        JR NC,HDS
        INC DE
HDS:    LD (HDATA),HL
        LD (HDATA+2),DE
        LD BC,(HDATA)
        LD HL,(HTOTAL)
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,(HDATA+2)
        LD HL,(HTOTAL+2)
        SBC HL,BC
        JP C,FAIL
        EX DE,HL
; FAT32 requires at least 65525 data clusters. The two reserved
; entries count towards the space required in each FAT.
HCOUNT: LD A,(HSPC)
HDIV:   SRL A
        JR C,HMIN
        SRL D
        RR E
        RR H
        RR L
        JR HDIV
HMIN:   LD A,(HROOT+3)
        OR A
        JP NZ,H16COUNT
        LD A,D
        OR E
        JR NZ,HLARGE
        LD BC,0FFF5H
        SBC HL,BC
        JP C,FAIL
        ADD HL,BC
HLARGE: INC HL
        LD A,H
        OR L
        JR NZ,HPLUS
        INC DE
HPLUS:  INC HL
        LD A,H
        OR L
        JR NZ,HMAX
        INC DE
HMAX:   LD (HLIMIT),HL
        LD (HLIMIT+2),DE
        ; Reject reserved cluster numbers and require ceil(limit/128)
        ; sectors per FAT. A four-byte comparison also handles padded FATs.
        LD BC,0FFF0H
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,00FFFH
        SBC HL,BC
        JP NC,FAIL
        LD HL,(HLIMIT)
        LD DE,(HLIMIT+2)
        LD BC,127
        ADD HL,BC
        JR NC,HROUND
        INC DE
HROUND: LD B,7
HFLOOR: SRL D
        RR E
        RR H
        RR L
        DJNZ HFLOOR
        LD B,H
        LD C,L
        LD HL,(HFAT)
        OR A
        SBC HL,BC
        LD HL,(HFAT+2)
        SBC HL,DE
        JP C,FAIL
        LD HL,(HBUF+44)
        LD DE,(HBUF+46)
        LD (HROOT),HL
        LD (HROOT+2),DE
        LD IX,HLIMIT-2
        CALL FVALID
        JP NC,FAIL
HPUBLISH:
        LD HL,HATTR
        LD DE,09008H
        LD BC,HBASE-HATTR
        LDIR
        LD A,(HTRY)
        LD (HUNIT),A
        JP OK
; Compare unsigned DE:HL with the current inclusive capacity in sectors.
HFITS:  PUSH HL
        LD B,H
        LD C,L
        LD HL,(HCAP)
        OR A
        SBC HL,BC
        LD HL,(HCAP+2)
        SBC HL,DE
        POP HL
        JP C,HERR
        RET
HBOOT:  LD A,013H
        LD (MCMD),A
        LD A,(HTRY)
        LD C,A
        CALL MIO
        LD A,C
        OR A
        JR NZ,HERR
        LD HL,(HBUF+510)
        LD DE,0AA55H
        SBC HL,DE
        RET Z
; Abort the calling operation. Nested extent checks signal failure
; with carry clear to the INSTALL loop.
HERR:   POP HL
        OR A
        JP FAIL
HABS:   LD BC,(HBASE)
        ADD HL,BC
        EX DE,HL
        LD BC,(HBASE+2)
        ADC HL,BC
        JP C,HERR
        BIT 7,H                  ; HBIOS reserves bit 31 for LBA mode
        JP NZ,HERR
        EX DE,HL
        RET
; Inclusive final sector must be inside the BPB volume.
HBOUND: PUSH HL
        PUSH DE
        LD BC,(HTOTAL)
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,(HTOTAL+2)
        SBC HL,BC
        POP DE
        POP HL
        RET C
        JR HERR
FATREAD:LD A,013H
        JR HIO
FATWRITE:LD A,014H
HIO:    LD (MCMD),A
        LD HL,(09000H)
        LD DE,(09002H)
        CALL HBOUND
        LD A,(MCMD)
        CP 014H
        JR NZ,HGO
        LD A,D
        OR E
        JR NZ,HGO
        LD BC,(HRES)
        PUSH HL
        OR A
        SBC HL,BC
        POP HL
        JR NC,HGO
        LD A,H
        OR A
        JP NZ,FAIL
        LD A,L
        CP 1
        JR Z,HGO
        CP 7
        JP NZ,FAIL
HGO:    CALL HABS
        LD A,(HUNIT)
        CP 255
        JP Z,FAIL
        LD C,A
        JP MIO
; Read a little-endian checkpoint into DE:BC and advance HL.
FGET:   LD C,(HL)
        INC HL
        LD B,(HL)
        INC HL
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        RET
; Carry iff 2 <= DE:HL < exclusive cluster limit. Preserve DE:HL.
FVALID: LD A,D
        OR E
        OR H
        JR NZ,FLIMIT
        LD A,L
        CP 2
        JP C,FBAD
FLIMIT: PUSH DE
        PUSH HL
        LD C,(IX+2)
        LD B,(IX+3)
        OR A
        SBC HL,BC
        EX DE,HL
        LD C,(IX+4)
        LD B,(IX+5)
        SBC HL,BC
        POP HL
        POP DE
        RET
; Input DE:HL = sector relative to the file. Select a checkpoint and
; calculate the offset in clusters. Keep all 20 sector bits.
MAPLBA: PUSH DE
        PUSH HL
        CALL CONTEXT
        PUSH HL
        POP IX
        POP HL
        POP DE
        LD A,(IX+0)
        DEC A
        AND L
        LD (FQUART),A
        LD A,(IX+0)
FCLDIV: SRL A
        JR C,FCLDONE
        SRL E
        RR H
        RR L
        JR FCLDIV
FCLDONE:LD A,(IX+1)
        AND 127
        LD BC,0
        JR Z,FBASE
        ; Build the within-group mask as the group index shifts down.
        PUSH HL
FGDIV:  SRL E
        RR H
        RR L
        SCF
        RL C
        RL B
        DEC A
        JR NZ,FGDIV
        POP DE
        LD A,C
        AND E
        LD C,A
        LD A,B
        AND D
        LD B,A
FBASE:  LD A,(IX+14)
        CP L
        JP C,FAIL
        LD (FWANT),BC
        LD C,L
        LD B,0
        CALL TABLE
        ADD HL,BC
        ADD HL,BC
        ADD HL,BC
        ADD HL,BC
        LD (FKEY),HL
        CALL FGET
        LD H,B
        LD L,C
        RES 7,D
        LD BC,(FWANT)
        BIT 6,D
        JR NZ,FWALK
        ADD HL,BC
        JR NC,FRESULT
        INC DE
FRESULT:CALL FVALID
        JP NC,FAIL
        LD BC,2
        OR A
        SBC HL,BC
        JR NC,FSCALE
        DEC DE
FSCALE: LD A,(IX+0)
FSHIFT: SRL A
        JR C,FADD
        ADD HL,HL
        RL E
        RL D
        JR FSHIFT
FADD:   LD A,(FQUART)
        OR L
        LD L,A
        LD C,(IX+6)
        LD B,(IX+7)
        ADD HL,BC
        EX DE,HL
        LD C,(IX+8)
        LD B,(IX+9)
        ADC HL,BC
        EX DE,HL
        LD B,(IX+15)
        LD C,5
        RET
; One sequential cursor tagged by the private device and group.
; A remount invalidates it. Backwards seeks restart at the checkpoint.
FWALK:  RES 6,D
        PUSH HL
        LD HL,(FTAG)
        PUSH DE
        LD DE,(FKEY)
        OR A
        SBC HL,DE
        POP DE
        POP HL
        JR NZ,FSTART
        PUSH HL
        LD HL,(FWANT)
        LD BC,(FPOS)
        OR A
        SBC HL,BC
        LD B,H
        LD C,L
        POP HL
        JR C,FREWIND
        LD HL,(FCURSOR)
        LD DE,(FCURSOR+2)
        JR FSTART
FREWIND:LD BC,(FWANT)
FSTART: LD A,255
        LD (FSECT+3),A
FSTEP:  LD A,B
        OR C
        JR Z,FCOMMIT
        DEC BC
        PUSH BC
        CALL FLINK
        POP BC
        JP NC,FAIL
        JR FSTEP
FCOMMIT:LD (FCURSOR),HL
        LD (FCURSOR+2),DE
        LD BC,(FKEY)
        LD (FTAG),BC
        LD BC,(FWANT)
        LD (FPOS),BC
        JP FRESULT
; Cache one FAT sector only within this walk. Other loader operations
; share BUF1, and no mounted image depends on the current HPROBE unit.
FLINK:  BIT 7,(IX+1)
        JR Z,F32LINK
        LD A,L
        LD (FENTRY),A
        JR FSEC
F32LINK:LD A,L
        AND 127
        LD (FENTRY),A
        ADD HL,HL
        RL E
        RL D
FSEC:   LD L,H
        LD H,E
        LD E,D
        LD D,0
        LD C,(IX+10)
        LD B,(IX+11)
        ADD HL,BC
        EX DE,HL
        LD C,(IX+12)
        LD B,(IX+13)
        ADC HL,BC
        EX DE,HL
        PUSH DE
        PUSH HL
        LD BC,(FSECT)
        OR A
        SBC HL,BC
        JR NZ,FMISS
        EX DE,HL
        LD BC,(FSECT+2)
        SBC HL,BC
FMISS:  POP HL
        POP DE
        JR Z,FHIT
        LD (FSECT),HL
        LD (FSECT+2),DE
        LD A,(IX+15)
        LD (NID),A
        PUSH IX
        PUSH IY
        CALL NREAD
        POP IY
        POP IX
        OR A
        RET NZ
FHIT:   LD A,(FENTRY)
        LD L,A
        LD H,0
        ADD HL,HL
        BIT 7,(IX+1)
        JR NZ,FWORD
        ADD HL,HL
FWORD:  LD BC,BUF1
        ADD HL,BC
        CALL FGET
        LD H,B
        LD L,C
        BIT 7,(IX+1)
        JR Z,F28
        LD DE,0
        JP FVALID
F28:    LD A,D
        AND 15
        LD D,A
        JP FVALID
; Loader scratch follows FTEMP. INSTALL invalidates FTAG before
; exposing any mapping, including the first one after a cold boot.
FENTRY  EQU FTEMP+16
FQUART  EQU FENTRY+1
FSECT   EQU FQUART+1
FTAG    EQU FSECT+4
FKEY    EQU FTAG+2
FCURSOR EQU FKEY+2
FPOS    EQU FCURSOR+4
FWANT   EQU FPOS+2
        IF COMBO EQ 1
; DE:HL is the exclusive FAT partition end. The native prefix includes
; slot 1. Reject overlap with any other occupied MBR slot, even when
; the BPB uses less than its declared partition. Never trust a wrapped end.
HGUARD: LD (HEND),HL
        LD (HEND+2),DE
        LD HL,(HBASE)
        LD BC,LASTHI*256
        OR A
        SBC HL,BC
        LD HL,(HBASE+2)
        LD BC,16
        SBC HL,BC
        JP C,HERR
        PUSH IX
        POP BC
        LD IX,HBUF+462
HSCAN:  PUSH IX
        POP HL
        OR A
        SBC HL,BC
        JR Z,HNEXT
        LD A,(IX+4)
        OR A
        JR Z,HNEXT
        LD L,(IX+8)
        LD H,(IX+9)
        LD E,(IX+10)
        LD D,(IX+11)
        PUSH BC
        PUSH DE
        PUSH HL
        LD BC,(HEND)
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,(HEND+2)
        SBC HL,BC
        POP HL
        POP DE
        JR NC,HSAFE
        LD C,(IX+12)
        LD B,(IX+13)
        ADD HL,BC
        EX DE,HL
        LD C,(IX+14)
        LD B,(IX+15)
        ADC HL,BC
        JR C,HCLASH
        LD B,H
        LD C,L
        LD HL,(HBASE)
        OR A
        SBC HL,DE
        LD HL,(HBASE+2)
        SBC HL,BC
        JR C,HCLASH
HSAFE:  POP BC
HNEXT:  LD DE,16
        ADD IX,DE
        PUSH IX
        POP HL
        LD A,L
        CP 254
        JR NZ,HSCAN
        PUSH BC
        POP IX
        RET
HCLASH: POP BC
        JP HERR
        ENDIF
