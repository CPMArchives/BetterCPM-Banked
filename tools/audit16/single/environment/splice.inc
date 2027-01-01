; HL suffix source, DE destination, BC count. Destination above source needs LDDR. Shrink clears the tail.
SPLICE:
        OR A
        SBC HL,DE
        JR Z,RECORD
        JR C,GROW
        PUSH HL
        ADD HL,DE
        LD A,B
        OR C
        JR Z,CLEAR
        LDIR
CLEAR:  POP BC
ZERO:   XOR A
        LD (DE),A
        INC DE
        DEC BC
        LD A,B
        OR C
        JR NZ,ZERO
        JR RECORD
GROW:   ADD HL,DE
        LD A,B
        OR C
        JR Z,RECORD
        ADD HL,BC
        DEC HL
        EX DE,HL
        ADD HL,BC
        DEC HL
        EX DE,HL
        LDDR
RECORD: LD A,(V_PREFIX+1)
        OR A
        JP NZ,PUBLISH
        JP INSREC
