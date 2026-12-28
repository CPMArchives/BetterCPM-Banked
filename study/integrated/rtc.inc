; Deterministic virtual seconds for boundary testing. E=1 advances.
        INC HL
        LD A,E
        OR A
        JR Z,READ
        INC (HL)
        LD A,(HL)
        CP 60
        JR C,READ
        LD (HL),0
READ:   LD L,(HL)
        LD H,0
        RET
