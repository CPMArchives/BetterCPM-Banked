; Compact CONFIG report. STAT uses detail.inc instead.
        LD DE,MXON
        CALL PRINT
        LD HL,MXREQ+MSINMANA
        CALL MXNUM
        LD DE,MXFREE
        CALL PRINT
        LD HL,MXREQ+MSINFREE
        CALL MXNUM
        LD DE,MXEOL
        CALL PRINT
        RET
MXON:   DB 'MMS 1.0 active   Managed bytes $'
MXFREE: DB '   Free bytes $'
