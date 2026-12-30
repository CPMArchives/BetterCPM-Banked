; Read the RTC calendar month, command 89h, low bit first.
        XOR A
        OUT (0C0H),A
        LD B,8
        LD C,089H
BITS:   LD A,C
        RRCA
        LD C,A
        AND 080H
        OR 010H
        OUT (0C0H),A
        OR 040H
        OUT (0C0H),A
        DJNZ BITS
        LD B,8
READ:   LD A,030H
        OUT (0C0H),A
        IN A,(0C0H)
        RRCA
        RR D
        LD A,070H
        OUT (0C0H),A
        DJNZ READ
        XOR A
        OUT (0C0H),A
        LD A,D
        OR A
        JR Z,FAILED
        CP 013H
        JR NC,FAILED
        AND 15
        CP 10
        JR NC,FAILED
        LD A,1
        RET
