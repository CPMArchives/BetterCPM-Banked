; Firmware owns the DSRTC. Read YY MM DD HH MM SS into private RAM.
        INC HL
        PUSH HL
        PUSH IX
        PUSH IY
        LD BC,02000H
        CALL 0FFF0H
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
