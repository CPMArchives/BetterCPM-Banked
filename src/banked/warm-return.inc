; Owner: recovery
; Exports: VIEWBAD STACKBAD CLEAN
; Imports: CANCEL FAIL LY_LERR RESETDMA
; Failure exits stay outside the shell. CLEAN also serves cold startup.
VIEWBAD:
        LD HL,VIEWERR
        JR GUARDERR
STACKBAD:
        LD HL,STACKERR
GUARDERR:
        LD A,(HL)
        OR A
        JP Z,FAIL
        OUT (1),A
        INC HL
        JR GUARDERR
VIEWERR: DB 'NDR GUARD',0
STACKERR: DB 'ENTRY STACK GUARD',0
CLEAN:  LD HL,CANCEL
        LD (1),HL
        XOR A
        LD (0048H),A
        LD (LY_LERR),A
        LD HL,0080H
        LD (HL),A
        LD DE,0081H
        LD BC,127
        LDIR
        JP RESETDMA
