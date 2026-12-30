; Private bank stays selected throughout this bounded request.
; The tested RC2014 service gate runs with IM1 and IRQ disabled.
        DI
        PUSH DE
        LD A,I
        PUSH AF
        LD A,H
        LD I,A
        DEC H
        DEC H
        LD DE,76+ISR
        ADD HL,DE
        EX DE,HL
        LD A,I
        LD H,A
        LD L,6
        LD (HL),E
        INC L
        LD (HL),D
; RC2014 uses vector 78h for non-daisy interrupts. Leave input unread.
        LD A,E
        ADD A,OTHER-ISR
        LD E,A
        JR NC,VECTOR
        INC D
VECTOR: LD L,078H
        LD (HL),E
        INC L
        LD (HL),D
        LD L,1
        LD (HL),0
        XOR A
        OUT (088H),A
        LD A,0A7H
        OUT (08BH),A
        POP BC
        POP DE
        PUSH BC
        LD A,E
        CP 32
        JR NC,PERIOD
        LD A,32
PERIOD: OUT (08BH),A
        IM 2
        LD BC,0
        EI
WAIT:   LD A,(HL)
        CP 3
        JR NC,DONE
        DEC BC
        LD A,B
        OR C
        JR NZ,WAIT
DONE:   DI
        LD A,3
        OUT (08BH),A
        IM 1
        POP AF
        LD I,A
        LD A,(HL)
        LD (HL),0
        LD L,A
        LD H,0
        RET
ISR:    PUSH AF
        INC (HL)
        LD A,(HL)
        CP 3
        JR NC,RETURN
        POP AF
        EI
        RETI
RETURN: POP AF
        RETI

; A pending console input ends this interval without consuming it.
OTHER:  LD (HL),255
        RETI
