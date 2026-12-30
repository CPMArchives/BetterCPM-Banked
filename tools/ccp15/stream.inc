; Only the private, sequential F0h stream calls CHUNK. A new stream
; always starts at E=0. IMAGE holds the group header until FINISH.
CHUNK:  LD A,E
        OR A
        JR NZ,FOLLOW
        CALL VERIFY
        JP NZ,BROKEN
        LD HL,WINDOW
        LD DE,GROUPID
        LD B,5
        CALL MATCH
        LD A,0
        LD (PART),A
        LD (IMAGE+5),A
        LD (TOTAL),A
        LD HL,0FFFFH
        LD (ROLL),HL
        JR NZ,BEGINM
        LD HL,WINDOW+8
        LD B,120
PADDED: OR (HL)
        INC HL
        DJNZ PADDED
        JP NZ,ERROR
        LD DE,IMAGE
        JR COPYIN
FOLLOW: LD HL,(ROLL)
        LD DE,WINDOW
        LD BC,128
        CALL CRC16
        LD (ROLL),HL
        LD A,(PART)
        OR A
        JR NZ,APPEND
BEGINM: LD A,(SERIAL)
        LD HL,TOTAL
        ADD A,(HL)
        CP 7
        JP NC,ERROR
        INC (HL)
        CALL SLOTADDR
        LD D,A
        LD E,0
        LD A,(WINDOW+60)
        OR A
        JR NZ,SHORTM
        LD A,4
        JR STORE
SHORTM: XOR A
        JR FULLM
APPEND: LD DE,(CURSOR)
STORE:  OR A
        JR Z,FULLM
        DEC A
FULLM:  LD (PART),A
COPYIN: LD HL,WINDOW
        LD BC,128
        LDIR
        LD (CURSOR),DE
        XOR A
        RET

PACKAGE:
        LD A,(OP)
        SUB 18
        ADD A,A
        ADD A,7
        LD (OP),A
        LD A,(PART)
        OR A
        JP NZ,ERROR
        LD A,(TOTAL)
        DEC A
        JR NZ,MULTI
        LD A,E
        CP 4
        JP NZ,ERROR
        JR MEMBERS
MULTI:  LD A,(IMAGE+5)
        CP E
        JP NZ,ERROR
        LD HL,(ROLL)
        LD DE,(IMAGE+6)
        OR A
        SBC HL,DE
        JP NZ,ERROR
        LD HL,CHECKSUM
        LD DE,BACKUP
        LD BC,7*STRIDE+3
        LDIR
        CALL MEMBERS
        RET Z
        LD HL,BACKUP
        LD DE,CHECKSUM
        LD BC,7*STRIDE+3
        LDIR
        JP ERROR
MEMBERS:
        XOR A
        LD (NITEMS),A
GNEXTM: CALL NEWPAGE
        LD H,A
        LD L,0
        LD DE,IMAGE
        LD BC,512
        LDIR
        ; A single unwrapped 512-byte driver uses normal registration.
        ; A group still goes through the driver's rollback policy.
        LD A,(TOTAL)
        DEC A
        JR Z,LARGE
        LD A,(IMAGE+60)
        SUB 1
        SBC A,A                  ; zero for compact, nonzero for large
DOMEMBER: CALL 061EBH
        RET NZ
        LD HL,NITEMS
        INC (HL)
        LD A,(TOTAL)
        CP (HL)
        JR NZ,GNEXTM
        JP VERIFY
PART    EQU 02F80H
TOTAL   EQU 02F81H
ROLL    EQU 02F82H
