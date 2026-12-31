; One expansion pass. Only selected text crosses from the host into the bounded output buffer.
V_EXPAND:
        CALL V_READY
        RET C
        LD HL,(V_CAP)
        LD A,H
        OR L
        RET Z
        LD HL,V_EXPBUF
        LD (V_OUT),HL
        XOR A
        LD (V_OLEN),A
        LD HL,CCP_DATA
        LD A,(CCP_COUNT)
        LD B,A
        IF V_ALIASES EQ 1
        ; Only the original first word is eligible. Reuse percent insertion
        ; and resume at the untouched tail. A miss restarts on the raw line.
        CALL CCP_PSKIP
        PUSH HL
        LD C,0
AL_SCAN:
        LD A,B
        OR A
        JR Z,AL_WORD
        LD A,(HL)
        CP ' '
        JR Z,AL_WORD
        INC HL
        INC C
        DEC B
        JR AL_SCAN
AL_WORD:
        POP DE
        PUSH HL
        PUSH BC
        EX DE,HL
        LD B,C
        CALL LOOKUP
        JR C,AL_MISS
        JR Z,AL_MISS
        BIT 7,C
        JR Z,AL_MISS
        LD IX,H_CCP_PSKIP
        CALL SERVICE                 ; leading spaces are not part of the first word
        JR VE_INSERT
AL_MISS:
        POP BC
        POP HL
        LD HL,CCP_DATA
        LD A,(CCP_COUNT)
        OR A
        RET Z
        LD C,A
        LD B,0
        LD A,'%'
        CPIR
        RET NZ
        LD HL,CCP_DATA
        LD A,(CCP_COUNT)
        LD B,A
        ENDIF
VE_NEXT:
        IF ROMWBW EQ 1
        LD A,B
        AND 31
        CALL Z,POLLIRQ
        ENDIF
        LD A,B
        OR A
        JP Z,VE_DONE
        LD A,(HL)
        INC HL
        DEC B
        CP '%'
        JR Z,VE_PERCENT
        CALL V_PUT
        RET C
        JP VE_NEXT
VE_PERCENT:
        LD A,B
        OR A
        JP Z,V_INVALID
        LD A,(HL)
        CP '%'
        JR NZ,VE_NAME
        INC HL
        DEC B
        CALL V_PUT
        RET C
        JP VE_NEXT
VE_NAME:
        LD (V_TOKEN),HL
        LD C,0
VE_SCAN:
        LD A,B
        OR A
        JP Z,V_INVALID
        LD A,(HL)
        INC HL
        DEC B
        CP '%'
        JR Z,VE_LOOKUP
        INC C
        LD A,C
        CP 9
        JP NC,V_INVALID
        JR VE_SCAN
VE_LOOKUP:
        PUSH HL
        PUSH BC
        LD HL,(V_TOKEN)
        LD B,C
        CALL LOOKUP
        JR C,VE_BADPOP
        JR Z,VE_UNDEF
        LD A,B
        OR A
        JR Z,VE_RESTORE
VE_INSERT: LD A,B
        OR A
        JR Z,VE_RESTORE
        LD A,(V_OLEN)
        ADD A,B
        CP 128
        JR NC,TOOBIG
        LD (V_OLEN),A
        LD C,B
        LD B,0
        EX DE,HL
        LD HL,(V_OUT)
        CALL READAT
        LD (V_OUT),HL
        JR VE_RESTORE
TOOBIG: LD DE,V_MOVER
        JR VE_POPERROR
VE_RESTORE:
        POP BC
        POP HL
        JP VE_NEXT
VE_UNDEF:
        LD DE,V_MUNDEF
        JR VE_POPERROR
VE_BADPOP:
        LD DE,V_MINVALID
VE_POPERROR:
        POP BC
        POP HL
        JP V_ERROR
VE_POPRETURN:
        POP BC
        POP HL
        RET
VE_DONE: LD A,1
        LD (CHANGED),A
        LD A,(V_OLEN)
        LD (CCP_COUNT),A
        OR A
        RET Z
        LD C,A
        LD B,0
        LD HL,V_EXPBUF
        LD DE,CCP_DATA
        LDIR
        OR A
        RET
V_PUT:
        PUSH HL
        PUSH AF
        LD A,(V_OLEN)
        CP 127
        JR Z,VP_FULL
        INC A
        LD (V_OLEN),A
        POP AF
        LD HL,(V_OUT)
        LD (HL),A
        INC HL
        LD (V_OUT),HL
        POP HL
        OR A
        RET
VP_FULL:
        POP AF
        POP HL
        LD DE,V_MOVER
        JP V_ERROR
