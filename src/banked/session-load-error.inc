; Owner: session
; Exports: REFUSED
; Imports: CANCEL CCP_MREAD CCP_MTOOBIG UB_ENTRY
REFUSED:
        LD SP,07400H
        CP 'O'
        LD DE,CCP_MTOOBIG
        JR Z,REPORT
        LD DE,CCP_MREAD
REPORT: LD C,9
        CALL UB_ENTRY
        JP CANCEL
