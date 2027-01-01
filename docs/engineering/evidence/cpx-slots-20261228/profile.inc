        LD      A,(HL)
        DEC A
        JP NZ,BCX_BAD
        INC HL
        LD A,(HL)
        INC HL
        INC HL
        INC HL
        PUSH HL
        POP IX
        OR A
        JR Z,BCX_ENUM
        CP 3
        JP NC,BCX_BAD
        LD B,A
        LD A,(HL)
        CP ' '
        JP Z,BCX_BAD
        PUSH BC
        CALL BCX_FIND
        POP DE
        JR NC,ABSENT
        DEC D
        JR Z,BCX_OK
; Remove. C is the index and HL points at the selected stem.
        PUSH HL
        LD B,0
        LD HL,VALUES
        ADD HL,BC
        LD A,3
        SUB C
        JR Z,FINAL
        LD B,A
SHIFT:  INC HL
        LD A,(HL)
        DEC HL
        LD (HL),A
        INC HL
        DJNZ SHIFT
FINAL:  LD (HL),0
        LD HL,CPTCOUNT
        DEC (HL)
        LD A,(HL)
        POP HL
        SUB C
        JR Z,BCX_OK
        ADD A,A
        ADD A,A
        ADD A,A
        LD C,A
        LD D,H
        LD E,L
        LD A,L
        ADD A,8
        LD L,A
        LDIR
        JR BCX_OK
ABSENT: DEC D
        JR NZ,BCX_OK
        LD A,C
        CP 4
        JR NC,BCX_BAD
        EX DE,HL
        PUSH IX
        POP HL
        LD BC,8
        LDIR
        LD HL,CPTCOUNT
        INC (HL)
BCX_OK: XOR A
        JR BCX_DONE
BCX_ENUM:
        LD A,(IX-2)
        LD B,A
        LD A,(CPTCOUNT)
        CP B
        JR Z,BCX_OK
        JR C,BCX_OK
        LD A,B
        ADD A,A
        ADD A,A
        ADD A,A
        ADD A,LOW CPTABLE
        LD L,A
        LD H,HIGH CPTABLE

        PUSH IX
        POP DE
        LD BC,8
        LDIR

        LD A,1
        JR BCX_DONE
BCX_FIND:
        LD A,(CPTCOUNT)
        LD B,A
        LD HL,CPTABLE
        LD C,0
        OR A
        RET Z
BCX_FLOOP:
        PUSH BC
        PUSH HL
        PUSH IX
        POP DE
        LD B,8
BCX_FBYTE:
        LD A,(DE)
        CP (HL)
        JR NZ,BCX_FMISS
        INC DE
        INC HL
        DJNZ BCX_FBYTE
        POP HL
        POP BC
        SCF
        RET
BCX_FMISS:
        POP HL
        LD DE,8
        ADD HL,DE
        POP BC
        INC C
        DJNZ BCX_FLOOP
        OR A
        RET
BCX_BAD: LD A,0FFH
