; Older HBIOS study images expose immutable per-letter slots. D can
; inspect them. Only the runtime volume provider can change bindings.
VDCOUNT EQU 16
VDDEC:  JP DECIMAL
LFILL:  LD (REQ),A
        CALL FETCH
        LD A,(REQ+1)
        LD (LDUNIT),A
        RET
LROWINFO:
        LD A,(LDUNIT)
        CP 16
        LD DE,UNASSIGNED
        JP NC,PRINT
        CALL HBNAME
        CALL PRINT
        LD HL,LDHOST
        CALL PUTS
        LD A,(REQ+76)
        CALL DECIMAL
        LD A,(REQ+75)
        CP 2
        RET NZ
        LD DE,TRACK
        CALL PRINT
        LD A,(REQ+77)
        JP DECIMAL
LDOPEN: LD HL,LDFIXED
        CALL PUTS
        CALL PAUSE
        JP LDTABLE
LDASK:  DB 'Drives [A-P] are fixed. [X] FDB workbench, ^C Return',13,10,0
LDHOST: DB '  unit ',0
LDFIXED:DB 'This BIOS has fixed assignments.',13,10,0
