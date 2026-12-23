; DUP operations 23 (describe), 25 (read) and 27 (write).
; 9000h holds a zero-based image sector, 9200h a single 512-byte buffer.
; Resolve the device anew on every transfer. Never take a physical LBA
; or a unit number from a transient.
MEDIA:  LD A,C
        CP 16
        JP NC,FAIL
        LD (INDEX),A
        CALL FOLLOW
        JP NC,FAIL
        CALL PINTEST
        LD A,(IX+2)
        OR A
        JP Z,FAIL
        LD A,(IX+0)
        CP 3
        JR Z,MOWNER
        CP 5
        JP C,FAIL
        LD A,(INDEX)
        INC A
        CP (IX+2)
        JP NZ,FAIL
MOWNER: LD A,B
        CP 23
        JR NZ,MSECTOR
        CALL ALIASES
        JP REPORT
MSECTOR:CP 27
        LD A,013H
        JR NZ,MDIR
        LD A,(IX+0)
        CP 3
        JR Z,MWRITE
        LD A,(IX+127)
        OR A
        JP NZ,FAIL
MWRITE: LD A,014H
MDIR:   LD (MCMD),A
        ; Compare offset*512 with the exact byte length, including
        ; the partial last sector of an IBM 3740 image.
        LD HL,(09000H)
        LD DE,(09002H)
        LD A,D
        OR A
        JP NZ,FAIL
        LD A,E
        CP 16
        JP NC,FAIL
        ADD HL,HL
        RL E
        LD B,E
        EX DE,HL
        CALL RECORD
        LD A,8
        ADD A,L
        LD L,A
        XOR A
        SUB (HL)
        INC HL
        LD A,E
        SBC A,(HL)
        INC HL
        LD A,D
        SBC A,(HL)
        INC HL
        LD A,B
        SBC A,(HL)
        JP NC,FAIL
        LD HL,(09000H)
        LD DE,(09002H)
        LD A,(IX+0)
        CP 3
        LD C,0
        JR Z,MIO
        CALL MIMAGE
        LD A,C
        CP 5
        JP NZ,FAIL
        LD C,B
MIO:    LD A,C
        LD (MUNIT),A
        SET 7,D
        LD B,012H
        CALL 0FFF0H
        OR A
        JP NZ,FAIL
        LD A,(MUNIT)
        LD C,A
        LD A,(MCMD)
        LD B,A
        LD A,(USER+1)
        LD D,A
        LD E,1
        LD HL,09200H
        CALL 0FFF0H
        OR A
        JP NZ,FAIL
        JP OK
MCMD:   DB 0
MUNIT:  DB 0
; Reuse the same validated FAT maps as normal BIOS transfers.
MIMAGE: JP LINBASE

; Shared loader-bank sector read for native discovery and FAT traversal.
        IF COMBO EQ 0
NID:    DB 0
        ENDIF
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
        RET

; The sixteen 512-byte maps stay at 5000..6FFF. Per-device geometry
; lives at 7D80..7E7F above the unit inventory, below the loader stack.
CONTEXT:LD A,(IY+0)
        RLCA
        RLCA
        RLCA
        RLCA
        LD L,A
        LD H,0
        LD DE,07D80H
        ADD HL,DE
        RET
; Build in scratch. Commit only after all checks and alias detection.
; 0 SPC, 1 shift (bit 7 selects fixed root), 2 limit, 6 data LBA, 10 FAT LBA, 14 last group, 15 unit.
; The first 80 bytes at 7800h hold links and pins. Work areas
; below BUF1 are filled on each operation, never read at cold start.
FTEMP   EQU 07850H
PREPMAP:LD A,(HUNIT)
        CP 255
        JP Z,FBAD
        LD (FTEMP+15),A
        LD A,(HSPC)
        LD (FTEMP),A
        LD HL,(HLIMIT)
        LD DE,(HLIMIT+2)
        LD (FTEMP+2),HL
        LD (FTEMP+4),DE
        LD HL,(HDATA)
        LD DE,(HDATA+2)
        CALL HABS
        LD (FTEMP+6),HL
        LD (FTEMP+8),DE
        LD HL,(HRES)
        LD DE,0
        CALL HABS
        LD (FTEMP+10),HL
        LD (FTEMP+12),DE
        ; Independently derive the last cluster index from size-1.
        LD HL,(09004H)
        LD DE,(09006H)
        LD A,H
        OR L
        JR NZ,FSIZED
        DEC DE
FSIZED: DEC HL
        LD L,H
        LD H,E
        LD E,D
        LD A,(HSPC)
FSDIV:  SRL E
        RR H
        RR L
        SRL A
        JR NZ,FSDIV
        LD B,0
FCOUNT: LD A,E
        OR H
        JR NZ,FHALF
        BIT 7,L
        JR Z,FGROUPS
FHALF:  SRL E
        RR H
        RR L
        INC B
        JR FCOUNT
FGROUPS:LD A,(HROOT+3)
        AND 128
        OR B
        LD (FTEMP+1),A
        LD A,L
        LD (FTEMP+14),A
        INC A
        LD B,A
        LD IX,FTEMP
        LD HL,LIST
FPOINT: PUSH BC
        CALL FGET
        PUSH HL
        LD H,B
        LD L,C
        LD A,D
        AND 0B0H
        CP 080H
        JR NZ,FINVALID
        RES 6,D
        RES 7,D
        CALL FVALID
        JR NC,FINVALID
        POP HL
        POP BC
        DJNZ FPOINT
        SCF
        RET
FINVALID:POP HL
        POP BC
FBAD:   OR A
        RET

; FAT16 must fit below the reserved markers. Check capacity in
; whole 256-entry FAT sectors including the two reserved entries.
H16COUNT:
        LD A,D
        OR E
        JP NZ,FAIL
        LD BC,4085
        SBC HL,BC
        JR C,H12COUNT
        ADD HL,BC
        LD A,(HPARTID)
        DEC A
        JP Z,FAIL
        LD BC,0FFEFH
        OR A
        SBC HL,BC
        JP NC,FAIL
        ADD HL,BC
        INC HL
        INC HL
        LD (HLIMIT),HL
        LD (HLIMIT+2),DE
        DEC HL
        LD L,H
        LD H,0
        LD BC,(HFAT)
        OR A
        SBC HL,BC
        JP NC,FAIL
        JP HPUBLISH

; Allow type 01 or standalone only. Keep the last cluster below FF0h.
H12COUNT:
        ADD HL,BC
        LD A,H
        OR L
        JP Z,FAIL
        LD A,(HPARTID)
        CP 2
        JP NC,FAIL
        LD BC,4079
        OR A
        SBC HL,BC
        JP NC,FAIL
        ADD HL,BC
        INC HL
        INC HL
        LD (HLIMIT),HL
        LD (HLIMIT+2),DE
        ; FAT bytes = ceil(3*limit/2). Require floor((3*limit-1)/1024) < sectors.
        LD B,H
        LD C,L
        ADD HL,HL
        ADD HL,BC
        DEC HL
        LD L,H
        SRL L
        SRL L
        LD H,0
        LD BC,(HFAT)
        OR A
        SBC HL,BC
        JP NC,FAIL
        JP HPUBLISH
; Read at n + floor(n/2). Save parity and handle byte 511 via FSECTOR.
F12LINK:
        LD B,H
        LD C,L
        SRL H
        RR L
        PUSH AF
        ADD HL,BC
        PUSH HL
        CALL F12BYTE
        POP HL
        JR NZ,F12ERR
        INC HL
        PUSH BC
        CALL F12BYTE
        LD H,C
        POP BC
        JR NZ,F12ERR
        LD L,C
        POP AF
        JR NC,F12EVEN
        LD B,4
F12ODD: SRL H
        RR L
        DJNZ F12ODD
F12EVEN:LD A,H
        AND 15
        LD H,A
        LD DE,0
        JP FVALID
F12ERR: POP AF
        OR A
        RET
F12BYTE:
        PUSH HL
        SRL H
        LD DE,0
        CALL FSECTOR
        POP HL
        RET NZ
        LD A,H
        AND 1
        ADD A,BUF1/256
        LD H,A
        LD C,(HL)
        XOR A
        RET
; Common BPB checks, in the first loader code region.
HBPB:   LD HL,HBUF+28
        LD DE,HBASE
        LD B,4
HHIDDEN:LD A,(DE)
        CP (HL)
        JP NZ,FAIL
        INC HL
        INC DE
        DJNZ HHIDDEN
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
        JP HFORMAT
