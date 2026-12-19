; Canonicalize the token-only clients' command tails to one space before
; each token, omitting trailing whitespace. Never use on free-form text.
        LD HL,81H
        LD DE,81H
        LD A,(80H)
        OR A
        JR Z,SPDONE
        CP 128
        JP NC,0
        LD A,(HL)
        CP ' '
        JR Z,SPVALID
        CP 9
        JR NZ,SPDONE
SPVALID: LD A,(80H)
        LD B,A
        LD C,0
SPNEXT: LD A,(HL)
        INC HL
        CP 9
        JR Z,SPGAP
        CP ' '
        JR Z,SPGAP
        BIT 0,C
        JR NZ,SPCOPY
        PUSH AF
        LD A,' '
        LD (DE),A
        INC DE
        POP AF
        INC C
SPCOPY: LD (DE),A
        INC DE
        JR SPLOOP
SPGAP:  LD C,0
SPLOOP: DJNZ SPNEXT
        LD A,E
        SUB 81H
        LD (80H),A
SPDONE:
