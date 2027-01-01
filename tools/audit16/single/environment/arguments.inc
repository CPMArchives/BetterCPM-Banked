; Called after UPPER preserves the original spelling in CCP_RAW.
V_KVAR: DB 'VAR'
        IF V_ALIASES EQ 1
V_KALIAS: DB 'ALIAS'
V_KIND EQU KIND_BYTE                         ; 0 = VAR, 80h = ALIAS
        ENDIF
V_COMMAND:
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF

        LD (V_KIND),A
        PUSH HL
        PUSH BC
        CALL V_READY
        JR NC,VALIDCMD
        POP BC
        POP HL
        RET
VALIDCMD:
        LD HL,V_KIND
        LD BC,1
        CALL PUT0
        POP BC
        POP HL
        LD DE,(V_CAP)
        LD A,D
        OR E
        LD DE,V_MOFF
        JP Z,VA_ERROR
        CALL CCP_PSKIP
        JP Z,VA_LIST
        XOR A
        LD (V_DELETE),A
        LD A,(HL)
        CP '/'
        JR NZ,VA_NAME
        INC HL
        DEC B
        LD A,B
        CP 2
        JP C,VA_INVALID
        LD A,(HL)
        AND 0DFH
        CP 'D'
        JR Z,DELETEARG
        LD DE,CCP_RAW-CCP_DATA
        ADD HL,DE
        JP V_SPECIAL
DELETEARG:
        INC HL
        DEC B
        LD A,(HL)
        CP ' '
        JP NZ,VA_INVALID
        CALL CCP_PSKIP
        LD A,1
        LD (V_DELETE),A
VA_NAME:
        LD (V_TOKEN),HL
        LD C,0
VA_SCAN:
        LD A,B
        OR A
        JR Z,VA_KEY
        LD A,(HL)
        CP ' '
        JR Z,VA_KEY
        CP '='
        JR Z,VA_KEY
        INC HL
        DEC B
        INC C
        JR VA_SCAN
