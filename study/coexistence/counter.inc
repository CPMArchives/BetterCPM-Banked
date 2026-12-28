; RC2014 emulator only. CTC 3, timer, no interrupts, prescaler 256.
        INC HL
        LD A,E
        OR A
        JR Z,STOP
        LD A,027H
        OUT (08BH),A
        LD A,197
        OUT (08BH),A
        IN A,(08BH)
        LD C,A
        LD B,0
WAIT:   IN A,(08BH)
        CP C
        JR NZ,CHANGED
        DJNZ WAIT
        LD A,3
        OUT (08BH),A
        LD HL,255
        RET
CHANGED:CP 197
        JR NC,STOP
        LD (HL),1
        LD HL,1
        RET
STOP:   LD A,3
        OUT (08BH),A
        LD (HL),0
        LD HL,0
        RET
