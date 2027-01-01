"""Isolated negative controls and zero-pool comparison. No public installation."""
def zero(build, lab):
 text=(lab/'empty.mac').read_text()
 build('zero',"""        LD IX,1234H
        LD IY,5678H
        LD HL,0A55AH
        LD (09FFEH),HL
        LD (0A600H),HL
        LD HL,0A000H
        LD DE,0A001H
        LD (HL),255
        LD BC,1535
        LDIR
        CALL ZSTATUS
        CP 255
        JP NZ,BAD
        LD A,H
        OR L
        OR D
        OR E
        JP NZ,BAD
        LD DE,ROWS
        CALL ZENTRY
        OR A
        JP NZ,BAD
        LD HL,0A000H
        LD BC,1536
SCAN:   LD A,(HL)
        OR A
        JP NZ,BAD
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,SCAN
        LD HL,(09FFEH)
        LD DE,0A55AH
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(0A600H)
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD DE,OVERLAP
        CALL ZENTRY
        CP 3
        JP NZ,BAD
        LD DE,SPACE
        CALL ZENTRY
        CP 9
        JP NZ,BAD
        LD HL,(SPACE+6)
        LD DE,1234H
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD DE,GOOD
        JR SHOW
BAD:    LD DE,FAIL
SHOW:   LD C,9
        CALL 5
        JP 0
ROWS:   DB 4,10,0,160
OVERLAP:DB 4,10
        DW OVERLAP
SPACE:  DB 10,0
        DW 1,0,1234H,5678H
GOOD:   DB 'Zero guards passed$'
FAIL:   DB 'Zero guards failed$'
"""+text)
 build('release',"""        LD BC,14*256+190
        LD DE,0
        CALL 0FD00H
        LD (RESULT),A
        LD HL,RESULT
        LD B,1
        CALL DUMP
        JP 0
RESULT: DB 255
""")
