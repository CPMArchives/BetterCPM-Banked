; Use the same common stack as FIRM. The banked leaf stack cannot be
; accessed while HBIOS restores its logical mapping after the copy.
        INC HL
        PUSH HL
        PUSH IX
        PUSH IY
        LD IX,0
        ADD IX,SP
        LD SP,0F800H
        PUSH IX
        LD BC,02000H
        CALL 0FFF0H
        DI
        LD B,A
        LD A,63
        OUT (079H),A
        LD A,B
        POP IX
        LD SP,IX
        POP IY
        POP IX
        POP HL
        OR A
        JR NZ,FAIL
        LD DE,5
        ADD HL,DE
        LD L,(HL)
        LD H,0
        RET
FAIL:   LD HL,255
        RET
