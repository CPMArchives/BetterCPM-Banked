; Owner: session
; Exports: WSETTLE WHANDOFF
; Imports: SYS CS_CANCEL ECP_STATE ASSOC_RETURN PDSWARM FAIL DRIVEMASK UB_ENTRY CLEAN CCP_STKTOP CCP_BOOTCMD
; In the command profile these links are the adapter SP and warm vector.
; The shell header installs its own private stack after transfer.
WHANDSP EQU CCP_STKTOP
WENTRY  EQU CCP_BOOTCMD
WSETTLE:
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
WHANDOFF:
        LD SP,WHANDSP
        JP WENTRY
