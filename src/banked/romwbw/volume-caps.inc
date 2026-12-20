SAVEMAP:
        JP DENIED
        JP DESCRIBE
; Drive configuration uses the guarded 181/49 service. Refuse old setters.
DENIED: LD HL,2
        LD A,L
        RET
DESCRIBE:
        PUSH AF
        LD L,A
        LD H,07BH
        LD A,(HL)
        LD (WINDOW+75),A
        CP 5
        JR NC,VIRTUAL
        LD A,(0780FH)
        LD (WINDOW+76),A
        LD DE,16
        ADD HL,DE
        LD A,(HL)
        LD (WINDOW+77),A
        POP AF
        RET
VIRTUAL:LD A,5
        LD (WINDOW+76),A
        POP AF
        RET
        END
