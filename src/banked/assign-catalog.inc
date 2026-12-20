; Transient table generated from the exact profiles admitted by this BIOS.
; One pointer per format. Each string starts with the padded eight-byte ID.
LDASK:  DB 'Select drive [A-P], [X] FDB workbench, ^C Return',13,10,0
LDPOINTER:
        ADD A,A
        LD E,A
        LD D,0
        LD HL,LDPTRS
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        EX DE,HL
        RET
LDPRINT:CALL LDPOINTER
        JP PUTS
LDETAIL:LD A,(LDUNIT)
        CP 16
        RET NC
        LD (VDRV),A
        CALL VDMASK
        JP VDDETAIL
LDHOLE: LD A,255
        LD (LDUNIT),A
        LD (LDFMT),A
        RET
LDUNSET:DB 'Unassigned',0
LDDONE: LD A,(INTERACT)
        OR A
        JP Z,DONE
        CALL PRINT
        CALL PAUSE
        JP LDTABLE
