; Only the matched overlay may retire the saved name or clear its state.
REVERT: BIT 6,A
        JR NZ,RESTORE
        DEC A
        LD (CPTCOUNT),A
        JR FINISH
RESTORE:AND 3
        ADD A,A
        ADD A,A
        ADD A,A
        ADD A,0E0H
        LD E,A
        LD D,04FH
        LD HL,03AB0H
        LD BC,8
        LDIR
        JR FINISH
COMMIT: LD A,(03ACFH)
        BIT 6,A
        JR Z,FINISH
        AND 3
        LD H,A
        LD L,0
        SRL H
        RR L
        LD DE,0218DH
        ADD HL,DE
        LD B,128
        XOR A
WIPE:   LD (HL),A
        INC HL
        DJNZ WIPE
FINISH: XOR A
        LD (03ACFH),A
        RET
