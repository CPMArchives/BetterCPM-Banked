        SUB 10
        JR Z,HOLD
        DEC A
        JR Z,RELEASE
        DEC A
        JR Z,QUEUE
        DEC A
        JR Z,DELIVER
        DEC A
        JR Z,SUBMIT
        DEC A
        JR NZ,NOTOK
        LD A,(IX+3)
        DEC A
NOTOK:  JP NZ,ERROR
        CALL BUFFER
        EX DE,HL
        LD A,(IX+0)
        CALL STATEPTR
        EX DE,HL
        LD BC,128
        LDIR
        DEC (IX+3)
        JR COMMIT
SUBMIT: CALL ISSHELL
        JR Z,EMPTYX
        LD A,(IX+3)
        OR A
        JR NZ,NOTOK
        CALL BUFFER
        EX DE,HL
        LD HL,WINDOW
        LD BC,128
        LDIR
        INC (IX+3)
        JR COMMIT
HOLD:   LD A,(IX+1)
        INC A
EMPTYX: JP Z,ERROR
        LD (IX+1),A
        JR COMMIT
RELEASE: LD A,(IX+1)
        OR A
        JR Z,EMPTYX
        DEC (IX+1)
        JR COMMIT
QUEUE:  LD A,(IX+2)
        OR A
        JR NZ,NOTOK
        LD (IX+4),E
        INC (IX+2)
        JR COMMIT
DELIVER: LD A,(IX+2)
        OR A
        JR Z,EMPTYX
        DEC (IX+2)
