; No pointer survives a new validation. Separate a long validation from lookup when the old transfer polls are absent.
CHANGED: DB 0
EXPIN:  XOR A
        LD (CHANGED),A
        LD HL,CCP_COUNT
        LD BC,1
        CALL GET0
        LD A,(CCP_COUNT)
        OR A
        RET Z
        LD C,A
        JP GET0
V_READY:
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF
        LD IX,H_V_READY
        CALL SERVICE
        RET C
        LD HL,V_CAP
        LD BC,8
        CALL GET0
        IF ROMWBW EQ 1
        LD HL,(V_END)
        LD DE,(V_OWNER)
        OR A
        SBC HL,DE
        LD A,H
        OR A
        JR NZ,DENSE
        LD A,L
        CP 64
        JR C,READY
DENSE:  CALL POLLIRQ
READY:
        ENDIF
        OR A
        RET
FRAME:  CALL V_READY
        RET C
        LD HL,(V_CAP)
        DEC H
        LD A,H
        OR L
        SCF
        RET NZ
        OR A
        RET
