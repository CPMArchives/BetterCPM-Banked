        XOR 1
        RET NZ
        CALL ISSHELL
        JR NZ,IDLEOK
        LD A,(IX+0)
        CALL STATEPTR
        LD A,(HL)
        OR A
        RET
IDLEOK: XOR A
        RET
ISSHELL: PUSH BC
        LD H,(IX+0)
        LD L,66
        LD DE,SHID
        LD B,4
        CALL MATCH
        POP BC
        RET
SHID:   DB 'SHLL'
REMOVE:
