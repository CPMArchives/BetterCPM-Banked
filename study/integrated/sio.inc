; Two virtual transmit channels. Each has a count and a last-byte latch.
        LD A,({unit})
        DEC A
        JR Z,LEFT
        INC HL
        INC HL
LEFT:   INC HL
        LD A,(KINDIO)
        CP 128
        JR Z,TX
        LD A,E
        CP 20
        JR Z,READ
        CP 22
        JR Z,LAST
        XOR A
        JR DONE
TX:     INC (HL)
        INC HL
        LD (HL),E
        LD A,3
        JR DONE
LAST:   INC HL
READ:   LD A,(HL)
DONE:   LD L,A
        LD H,0
        RET
