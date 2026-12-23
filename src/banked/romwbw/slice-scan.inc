; Cold boot only. START clears this code before restoring drive rows.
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
