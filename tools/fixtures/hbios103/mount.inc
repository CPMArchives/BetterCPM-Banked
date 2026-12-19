; Select an IBM 3740 archive by number. Keep ordinary /L queries intact.
PARSE:  LD A,(80H)
        CP 5
        JP C,LIST
        LD HL,(81H)
        LD DE,04420H
        OR A
        SBC HL,DE
        JP NZ,LIST
        LD HL,(83H)
        LD DE,0203AH
        OR A
        SBC HL,DE
        JP NZ,HELP
        LD A,(80H)
        SUB 4
        CP 4
        JP NC,HELP
        LD B,A
        CP 2
        JR NZ,NUMBER
        LD HL,(85H)
        LD DE,0552FH
        OR A
        SBC HL,DE
        JR Z,SWITCH
NUMBER: LD HL,0
        LD IX,085H
DIGIT:  LD A,(IX+0)
        SUB '0'
        CP 10
        JP NC,HELP
        INC IX
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        LD E,A
        LD D,0
        ADD HL,DE
        DJNZ DIGIT
        LD A,H
        OR L
        JP Z,HELP
SWITCH: PUSH HL
        LD C,25
        CALL 5
        CP 3
        JR Z,BUSY
        LD DE,8
        LD C,37
        CALL 5
        OR A
        JR NZ,BUSY
        POP DE
        PUSH DE
        LD BC,049B5H
        CALL 5
        POP DE
        OR A
        LD HL,ERROR
        JR NZ,SAY
        LD A,D
        OR E
        LD HL,OFFLINE
        JR Z,SAY
        LD HL,READY
        JR SAY
BUSY:   POP HL
        LD HL,LEAVE
SAY:    EX DE,HL
        CALL PRINT
        JP 0
READY:  DB 'D: IBM 3740 mounted read only',13,10,'$'
OFFLINE: DB 'D: offline',13,10,'$'
ERROR:  DB 'Image unavailable. Assignment unchanged.',13,10,'$'
LEAVE:  DB 'Leave D: before changing images.',13,10,'$'
        END
