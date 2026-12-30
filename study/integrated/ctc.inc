; A virtual down-counter. E=0 samples without advancing, 255 clocks once.
        INC HL
        LD A,E
        OR A
        JR Z,READ
        INC A
        JR Z,TICK
        LD (HL),E
        JR READ
TICK:   LD A,(HL)
        OR A
        JR Z,READ
        DEC (HL)
READ:   LD L,(HL)
        LD H,0
        RET
