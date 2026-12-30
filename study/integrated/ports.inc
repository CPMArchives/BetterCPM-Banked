; cpmsim file-backed outputs. Only emit bytes on a LIST write.
        LD A,(KINDIO)
        CP 128
        LD HL,0
        RET NZ
        LD A,({unit})
        DEC A
        LD A,E
        JR NZ,AUX
        OUT (3),A
        JR DONE
AUX:    OUT (5),A
DONE:   LD L,3
        RET
