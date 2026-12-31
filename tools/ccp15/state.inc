; Bank 0, command-handler lifetime only. Request HL=eight-byte padded stem,
; DE=nonzero schema, B=1..124. Carry on failure. HL=data on success.
        JP ACQUIRE
        JP REMOVE
POOL    EQU 0218DH
COUNT   EQU 04FDFH
TABLE   EQU 04FE0H
ACQUIRE:
        LD A,(04FDEH)
        OR A
        JR Z,FAIL
        LD A,D
        OR E
        JR Z,FAIL
        LD A,B
        DEC A
        CP 124
        JR NC,FAIL
        PUSH DE
        PUSH BC
        LD DE,TABLE
        LD C,0
SEARCH: LD A,(COUNT)
        CP C
        JR Z,MISSING
        PUSH HL
        PUSH DE
        LD B,8
MATCH:  LD A,(DE)
        CP (HL)
        JR NZ,NEXT
        INC DE
        INC HL
        DJNZ MATCH
        POP DE
        POP HL
        CALL RECORD
        POP BC
        POP DE
        LD A,(HL)
        CP E
        JR NZ,NEW
        INC HL
        LD A,(HL)
        DEC HL
        CP D
        JR NZ,NEW
        INC HL
        INC HL
        LD A,(HL)
        DEC HL
        DEC HL
        CP B
        JR Z,READY
NEW:    PUSH HL
        PUSH BC
        CALL CLEAR
        POP BC
        POP HL
        LD (HL),E
        INC HL
        LD (HL),D
        INC HL
        LD (HL),B
        DEC HL
        DEC HL
READY:  LD DE,4
        ADD HL,DE
        OR A
        RET
NEXT:   POP HL
        LD DE,8
        ADD HL,DE
        EX DE,HL
        POP HL
        INC C
        JR SEARCH
MISSING:POP BC
        POP DE
FAIL:   SCF
        RET
RECORD: LD H,0
        LD L,C
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,POOL
        ADD HL,DE
        RET
REMOVE: PUSH HL
        PUSH BC
        LD A,(PENDING)
        OR A
        JR Z,SHIFTREC
        DEC A
        CP C
        JR C,SHIFTREC
        JR NZ,EARLIER
        LD A,(COUNT)
        LD HL,PENDING
        CP (HL)
        JR NZ,SHIFTREC
        XOR A
EARLIER: LD (PENDING),A
SHIFTREC: CALL RECORD
        LD A,3
        SUB C
        JR Z,LAST
        PUSH HL
        LD DE,128
        ADD HL,DE
        POP DE
        LD BC,128
SHIFT:  PUSH BC
        LDIR
        POP BC
        DEC A
        JR NZ,SHIFT
        EX DE,HL
LAST:   CALL CLEAR
        POP BC
        POP HL
        RET
CLEAR:  XOR A
        LD B,128
WIPE:   LD (HL),A
        INC HL
        DJNZ WIPE
        RET
; The public append path calls this instead of its three-byte count store.
        DS 03A80H-$,0
APPEND: LD HL,PENDING
        LD B,A
        LD A,(HL)
        OR A
        LD A,B
        JR NZ,STORE
        LD (HL),A
STORE:  LD (COUNT),A
        RET
        DS 03ACFH-$,0
PENDING: DB 0
