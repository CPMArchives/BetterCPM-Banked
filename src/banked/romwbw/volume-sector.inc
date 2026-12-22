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
MIMAGE: CP 6
        JP Z,LINBASE
        JP FDSECTOR
