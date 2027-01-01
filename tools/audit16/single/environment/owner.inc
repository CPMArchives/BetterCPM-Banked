; Host checks the bound descriptor, records, ordering and padding. Carry stops this consumer.
V_READY:
        LD HL,LY_PD2
        LD DE,V_HEAD
        LD B,12
VR_HEAD:
        LD A,(DE)
        CP (HL)
        JP NZ,V_FATAL
        INC DE
        INC HL
        DJNZ VR_HEAD
        LD HL,(V_CAP)
        LD A,H
        OR L
        RET Z
        DEC HL
        DEC HL
        EX DE,HL
        LD HL,(V_OWNER)
        LD C,(HL)
        INC HL
        LD B,(HL)
        INC HL
        LD (V_FIRST),HL
        PUSH HL
        EX DE,HL
        OR A
        SBC HL,BC
        POP HL
        JP C,V_CORRUPT
        ADD HL,BC
        LD (V_END),HL
        LD HL,0
        LD (V_PREV),HL
        LD HL,(V_FIRST)
VR_RECORD:
        LD DE,(V_END)
        OR A
        SBC HL,DE
        ADD HL,DE
        JP Z,VR_PAD
        JP NC,V_CORRUPT
        INC HL                         ; both record-header bytes must be owned
        OR A
        SBC HL,DE
        ADD HL,DE
        DEC HL
        JP NC,V_CORRUPT
        LD (V_CUR),HL
        LD A,(HL)
        DEC A
        CP 8
        JP NC,V_CORRUPT
        INC A
        LD B,A
        INC HL
        LD A,(HL)
        IF V_ALIASES EQ 1
        AND 127
        ELSE
        CP 128
        JP NC,V_CORRUPT
        ENDIF
        INC HL
        LD (V_NAME),HL
        ADD A,B
        LD E,A
        LD D,0
        ADD HL,DE
        LD (V_NEXT),HL
        LD DE,(V_END)
        OR A
        SBC HL,DE
        JP C,VR_NBOUND
        JP NZ,V_CORRUPT
VR_NBOUND:
        LD HL,(V_NAME)
        PUSH BC
        CALL V_IDENT
        POP BC
        JP C,V_CORRUPT
        LD DE,V_KEY
VR_CANON:
        LD A,(DE)
        CP (HL)
        JP NZ,V_CORRUPT
        INC DE
        INC HL
        DJNZ VR_CANON
        LD HL,(V_CUR)
        CALL V_TEXT
        IF V_ALIASES EQ 1
        JR Z,VR_PLAIN
        PUSH HL
        PUSH BC
        CALL V_ALIASOK
        POP BC
        POP HL
        JP C,V_CORRUPT
VR_PLAIN:
        ENDIF
        LD A,B
        OR A
        JR Z,VR_ORDER
VR_VALUE:
        LD A,(HL)
        CP 32
        JR C,V_CORRUPT
        CP 127
        JR NC,V_CORRUPT
        INC HL
        DJNZ VR_VALUE
VR_ORDER:
        LD HL,(V_PREV)
        LD A,H
        OR L
        JR Z,VR_ADVANCE
        CALL V_CMPKEY
        JR Z,V_CORRUPT
        JR C,V_CORRUPT
VR_ADVANCE:
        LD HL,(V_CUR)
        LD (V_PREV),HL
        LD HL,(V_NEXT)
        JP VR_RECORD
VR_PAD:
        LD HL,(V_OWNER)
        LD BC,(V_CAP)
        ADD HL,BC
        OR A
        SBC HL,DE
        RET Z
        DEC HL
        LD B,L
        INC B
        INC H
        LD C,H
        EX DE,HL
        XOR A
VR_ZERO: OR (HL)
        INC HL
        DJNZ VR_ZERO
        DEC C
        JR NZ,VR_ZERO
        OR A
        JR NZ,V_CORRUPT
        RET
V_CORRUPT:
        LD HL,(V_OWNER)
        LD BC,(V_CAP)
        XOR A
VR_CLEAR:
        LD (HL),A
        INC HL
        DEC BC
        LD A,B
        OR C
        JR Z,VR_RESET
        XOR A
        JR VR_CLEAR
VR_RESET:
        LD DE,V_MRESET
        JP V_ERROR
V_FATAL:
        LD DE,V_MFATAL
        LD C,9
        CALL BDOS
VF_STOP: JR VF_STOP
