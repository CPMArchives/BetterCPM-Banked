; Accept D: on the template as a default for a bare source.
; Validate the entire resolved source selection before the first mutation.
RF_PREFIX:
        CALL RF_TRIM
        LD A,0FFH
        LD (RF_DEST),A
        LD A,B
        CP 2
        JR C,RF_OK
        INC HL
        LD A,(HL)
        DEC HL
        CP ':'
        JR NZ,RF_OK
        LD A,(HL)
        SUB 'A'
        CP 16
        JR NC,RF_BAD
        LD (RF_DEST),A
        INC HL
        INC HL
        DEC B
        DEC B
        OR A
        RET
RF_DEFAULT:
        LD A,(RF_DEST)
        CP 0FFH
        RET NZ
        LD A,(BC_DSAVE)
        RET
RF_MATCH:
        LD A,(RF_DEST)
        CP 0FFH
        RET Z
        LD BC,0
RF_NEXTDU:
        CALL DU_NEXT
        JR C,RF_OK
        LD A,(RF_DEST)
        CP D
        JR NZ,RF_BAD
        LD A,(BC_USAVE)
        CP E
        JR NZ,RF_BAD
        JR RF_NEXTDU
RF_BAD: SCF
        RET
RF_OK:  OR A
        RET
RF_DEST: DB 0FFH
