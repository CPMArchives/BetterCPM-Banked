; RC2014 SIO B only. HBIOS already configured serial parameters.
        LD A,({unit})
        CP 2
        JR NZ,OFF
        IN A,(082H)
        AND 4
        JR Z,BUSY
        LD A,(KINDIO)
        CP 128
        JR NZ,STATUS
        LD A,E
        OUT (083H),A
        LD HL,3
        RET
STATUS: LD HL,0
        RET
BUSY:   LD HL,1
        RET
OFF:    LD HL,4
        RET
