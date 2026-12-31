; Owner: recovery
; Exports: CANCEL AGAIN CLEAN
; Imports: CCP_BOOTCMD CCP_STKTOP CHECKVIEW CS_CANCEL DRIVEMASK ENTRYGUARD FAIL LY_LERR PDSWARM RESETDMA STATE SYS UB_ENTRY UB_STACK ECP_STATE ASSOC_RETURN
CANCEL: LD SP,07400H
        ; An aborted command cannot supply a dependable user IOBYTE.
        LD A,(3)
        AND 0FCH
        OR 1
        LD (3),A
        LD HL,SYS+095H
        SET 2,(HL)
        LD A,1
        LD (STATE),A
AGAIN:  LD SP,07400H
        LD A,(UB_STACK)
        CP 05AH
        JP NZ,FAIL
        CALL CHECKVIEW
        JR NZ,VIEWBAD
        LD A,(ENTRYGUARD)
        CP 05AH
        JR NZ,STACKBAD
        LD A,(SYS+095H)
        BIT 2,A
        CALL NZ,CS_CANCEL
        CALL PDSWARM
        JP NZ,FAIL
; @native@
        LD DE,DRIVEMASK
; @reference@
        ; Standard resets disk state on warm entry. Reset just B here
        ; since Function 13 would select the raw bootstrap on A.
        LD DE,2
; @end-drives@
        LD C,37
        CALL UB_ENTRY
        CALL CLEAN
        ; PW_BIND patched the retained CCP on cold entry. Do not apply
        ; the fixups twice. The empty CPX profile has no callbacks.
        LD SP,CCP_STKTOP
        JP CCP_BOOTCMD
; Use the trial's raw diagnostic port. Never run the CCP or BDOS on
; a failed guard and never repaint evidence to permit another launch.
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
