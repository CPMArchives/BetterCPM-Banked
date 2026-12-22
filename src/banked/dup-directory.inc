; FDF row bytes 102..105 give the first physical sector and span.
; Each floppy sector has a four-bit mask of directory records.
QUICK:  LD HL,(094E6H)
        LD (OFFSET),HL
        LD HL,(094E8H)
        LD A,H
        OR L
        JP Z,FAIL
        LD (SECTORS),HL
        LD HL,094EAH
        LD (MASKPTR),HL
EACH:   LD A,(0948FH)
        OR A
        LD A,15
        JR NZ,MASKED
        LD HL,(MASKPTR)
        LD A,(HL)
        INC HL
        LD (MASKPTR),HL
MASKED: OR A
        JR Z,SKIP
        PUSH AF
        CALL LOCATION
        CALL READ
        POP AF
        CALL ERASEMASK
        CALL VERIFIED
SKIP:   LD HL,(OFFSET)
        INC HL
        LD (OFFSET),HL
        LD HL,(SECTORS)
        DEC HL
        LD (SECTORS),HL
        LD A,H
        OR L
        JP NZ,EACH
        JP FINISH
ERASEMASK:LD C,A
        LD HL,BUF
        LD B,4
QUARTER:SRL C
        JR NC,UNTOUCHED
        PUSH BC
        LD B,128
ERASE:  LD (HL),0E5H
        INC HL
        DJNZ ERASE
        POP BC
        JR ADVANCE
UNTOUCHED:LD DE,128
        ADD HL,DE
ADVANCE:DJNZ QUARTER
        RET
