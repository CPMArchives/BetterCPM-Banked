; Operation 29 probes one HBIOS unit. Only publish the unit after the
; entire volume fits. Operations 1,21 and INSTALL use relative sectors.
HBUF    EQU 09200H
HUNIT:  DB 255
HTRY:   DB 0
; HATTR through HROOT are returned at 9008h for the FAT transients.
HATTR:  DB 0
HID:    DB 0
HTYPE:  DB 0
HRES:   DW 0
HSPC:   DB 0
HFAT:   DW 0,0
HDATA:  DW 0,0
HLIMIT: DW 0,0
HROOT:  DW 0,0
HBASE:  DW 0,0
HTOTAL: DW 0,0
HCAP:   DW 0,0
HPROBE: LD A,255
        LD (HUNIT),A
        LD A,(BOOTUNIT)
        CP C
        JP Z,FAIL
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
        CALL HBOOT
        LD HL,(HBUF+11)
        LD DE,512
        OR A
        SBC HL,DE
        JR NZ,HMBR
        LD A,(HBUF)
        CP 0EBH
        JR Z,HBPB
        CP 0E9H
        JR Z,HBPB
HMBR:   LD IX,HBUF+446
        LD B,4
HENTRY: LD A,(IX+4)
        CP 11
        JR Z,HPART
        CP 12
        JR Z,HPART
        LD DE,16
        ADD IX,DE
        DJNZ HENTRY
        JP FAIL
HPART:  LD L,(IX+8)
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
HBPB:   LD HL,(HBUF+28)
        LD DE,(HBASE)
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD HL,(HBUF+30)
        LD DE,(HBASE+2)
        SBC HL,DE
        JP NZ,FAIL
        LD HL,(HBUF+11)
        LD DE,512
        OR A
        SBC HL,DE
        JP NZ,FAIL
        ; Power-of-two sectors per cluster, 512 bytes through 32 KiB.
        LD A,(HBUF+13)
        LD (HSPC),A
        LD B,A
        DEC A
        CP 64
        JP NC,FAIL
        AND B
        JP NZ,FAIL
        LD A,(HBUF+16)
        CP 2
        JP NZ,FAIL
        LD HL,(HBUF+17)
        LD DE,(HBUF+19)
        LD A,H
        OR L
        OR D
        OR E
        LD HL,(HBUF+22)
        OR H
        OR L
        LD HL,(HBUF+40)
        OR H
        OR L
        LD HL,(HBUF+42)
        OR H
        OR L
        JP NZ,FAIL
        LD HL,(HBUF+32)
        LD DE,(HBUF+34)
        LD (HTOTAL),HL
        LD (HTOTAL+2),DE
        CALL HFITS
        CALL HABS
        LD HL,(HBUF+14)
        LD A,H
        OR A
        JR NZ,HRS
        LD A,L
        CP 8
        JP C,FAIL
HRS:    LD (HRES),HL
        LD HL,(HBUF+36)
        LD DE,(HBUF+38)
        LD A,D
        CP 040H
        JP NC,FAIL
        LD (HFAT),HL
        LD (HFAT+2),DE
        ADD HL,HL
        RL E
        RL D
        LD BC,(HRES)
        ADD HL,BC
        JR NC,HDSTART
        INC DE
HDSTART:LD (HDATA),HL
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
HMIN:   LD A,D
        OR A
        JR NZ,HLARGE
        LD A,E
        OR A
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
        LD BC,2
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,0
        SBC HL,BC
        JP C,FAIL
        LD HL,(HROOT)
        LD BC,(HLIMIT)
        OR A
        SBC HL,BC
        LD HL,(HROOT+2)
        LD BC,(HLIMIT+2)
        SBC HL,BC
        JP NC,FAIL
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
; Convert a complete, cluster-aligned relative extent to absolute LBA.
HSIZE:  DW 0
        DB 0
HEXTENT:LD L,(IX+0)
        LD H,(IX+1)
        LD E,(IX+2)
        LD D,(IX+3)
        LD BC,(HDATA)
        OR A
        SBC HL,BC
        LD A,(HSPC)
        DEC A
        AND L
        RET NZ
        LD L,(IX+0)
        LD H,(IX+1)
        LD BC,(HDATA)
        OR A
        SBC HL,BC
        EX DE,HL
        LD BC,(HDATA+2)
        SBC HL,BC
        JR C,HBADMAP
        LD L,(IX+0)
        LD H,(IX+1)
        LD E,(IX+2)
        LD D,(IX+3)
        LD BC,(HSIZE)
        ADD HL,BC
        LD A,(HSIZE+2)
        ADC A,E
        LD E,A
        JR NC,HECHECK
        INC D
HECHECK:BIT 7,D
        JR NZ,HBADMAP
        LD A,H
        OR L
        JR NZ,HLAST
        DEC DE
HLAST:  DEC HL
        CALL HBOUND
        LD L,(IX+0)
        LD H,(IX+1)
        LD E,(IX+2)
        LD D,(IX+3)
        CALL HABS
        LD (IX+0),L
        LD (IX+1),H
        LD (IX+2),E
        LD (IX+3),D
        SCF
        RET
HBADMAP:OR A
        RET
