        CALL MONFILE
        JP Z,CCP_GSYNTAX
        LD C,35
        CALL BDOS
        INC A
        JP Z,CCP_GNOFILE
        LD A,(CCP_FCB+35)
        OR A
        JR NZ,CCP_GBIG
        ; Bank 0 owns BDOS DMA. Preflight the entire span before the
        ; first application write. The seventh shift also catches bit 9.
        LD HL,(CCP_FCB+33)
        LD B,7
CCP_GMUL:
        ADD HL,HL
        JR C,CCP_GBIG
        DJNZ CCP_GMUL
        LD DE,(CCP_TADDR)
        ADD HL,DE
        JR C,CCP_GBIG
        EX DE,HL
        LD HL,(LY_SYS+08CH)
        SBC HL,DE
        JR C,CCP_GBIG
        LD DE,CCP_FCB
        LD C,15
        CALL BDOS
        INC A
        JR Z,CCP_GNOFILE
        CALL MONDMA
        ; At most 58 records fit below the Banked CCP at 1E00h.
        LD A,(CCP_FCB+33)
        LD B,A
        LD HL,(CCP_TADDR)
        OR A
        JR Z,CCP_GDONE
CCP_GRLOOP:
        PUSH BC
        PUSH HL
        LD DE,CCP_FCB
        LD C,20
        CALL BDOS
        POP DE
        OR A
        JR NZ,MONFAIL
        LD HL,0080H
        LD C,128
        CALL MONPUT
MONFAIL:
        POP BC
        JR NZ,CCP_GREAD
        DJNZ CCP_GRLOOP
