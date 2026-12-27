; Polled channel 0 and 2 countdown with interrupts disabled at device.
        LD C,088H
TEST:   LD A,7
        OUT (C),A
        LD A,200
        OUT (C),A
        IN D,(C)
        LD B,0
DELAY:  DJNZ DELAY
        IN E,(C)
        LD A,3
        OUT (C),A
        LD A,D
        CP E
        JR Z,FAILED
        INC C
        INC C
        LD A,C
        CP 08CH
        JR NZ,TEST
        LD A,5
        RET
