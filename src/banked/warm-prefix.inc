; Owner: recovery
; Exports: AGAIN
; Imports: UB_STACK CHECKVIEW ENTRYGUARD FAIL VIEWBAD STACKBAD
; Shared machine checks. Fall through to WSETTLE only on success.
AGAIN:  LD SP,07400H
        LD A,(UB_STACK)
        CP 05AH
        JP NZ,FAIL
        CALL CHECKVIEW
        JR NZ,VIEWBAD
        LD A,(ENTRYGUARD)
        CP 05AH
        JR NZ,STACKBAD
