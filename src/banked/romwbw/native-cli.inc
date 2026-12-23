 ; Shared CONFIG and ASSIGN unit inventory. Operation 31 also supplies
; immutable native and RAM profiles to ASSIGN at 9700h and 9780h.
NTAB    EQU 09600H
NINIT:  LD DE,31
        LD BC,049B5H
        CALL 5
        OR A
        LD DE,NNEED
        JP NZ,DONE
        LD HL,NTAB+66
        LD DE,VHDFMT
        LD BC,8
        LDIR
        RET
NNEED:  DB 'Requires matching Banked RomWBW storage services.',13,10,'$'
; Return a zero-terminated HBIOS name. Preserve the table for reuse.
NNAME:  LD (NSEL),A
        ADD A,A
        ADD A,A
        LD H,096H
        LD L,A
        LD A,(HL)
        OR A
        RET Z
        LD (NMAX),A
        INC HL
        LD A,(HL)
        INC HL
        LD B,(HL)
        INC HL
        LD C,(HL)
        LD HL,NUSB
        CP 033H
        JR Z,NBUILD
        LD HL,NSD
        CP 032H
        JR Z,NBUILD
        LD A,C
        CP 3
        LD HL,NIDE
        JR Z,NBUILD
        LD A,(NSEL)
        LD B,A
        LD HL,NDU
NBUILD: LD DE,NBUF
NCPY:   LD A,(HL)
        OR A
        JR Z,NSUFF
        LD (DE),A
        INC HL
        INC DE
        JR NCPY
NSUFF:  LD A,B
        CP 10
        JR C,NONE
        LD A,'1'
        LD (DE),A
        INC DE
        LD A,B
        SUB 10
NONE:   ADD A,'0'
        LD (DE),A
        INC DE
        XOR A
        LD (DE),A
        LD HL,NBUF
        INC A
        RET
; Match an exact device token ending in space, colon or NUL.
NFIND:  XOR A
NTRY:   PUSH HL
        CALL NNAME
        EX DE,HL
        POP HL
        JR Z,NNEXT
        PUSH HL
NLOOP:  LD A,(DE)
        OR A
        JR Z,NEND
        CP (HL)
        JR Z,NCHAR
        CP '0'
        JR NZ,NMISS
        LD A,(HL)
        CP ':'
        JR Z,NOK
        JR NMISS
NCHAR:
        INC HL
        INC DE
        JR NLOOP
NEND:   LD A,(HL)
        OR A
        JR Z,NOK
        CP ':'
        JR Z,NOK
        CP ' '
        JR Z,NOK
NMISS:  POP HL
NNEXT:  LD A,(NSEL)
        INC A
        CP 16
        JR NZ,NTRY
        SCF
        RET
NOK:    POP DE
        LD A,(NSEL)
        OR A
        RET
NUSB:   DB 'USB',0
NSD:    DB 'SD',0
NIDE:   DB 'IDE',0
NDU:    DB 'DU',0
NBUF:   DS 6,0
NSEL:   DB 0
NMAX:   DB 0
