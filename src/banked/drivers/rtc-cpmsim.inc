; rtc80 in the cold boot default BCD mode.
        IN A,(25)
        OR A
        JR NZ,FAIL
        XOR A
        OUT (25),A
        IN A,(26)
        LD L,A
        LD H,0
        RET
FAIL:   LD HL,255
        RET
