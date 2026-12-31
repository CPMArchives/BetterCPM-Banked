; Shell policy. Expansion precedes normalization. ECP may resume directly at FINAL.
TOP:
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF
        LD IX,H_ECP_RESUME
        CALL SERVICE
        LD IX,H_READER
        CALL SERVICE
DISPATCH:
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF
        LD IX,H_CCP_REM
        CALL SERVICE
        JP Z,TOP
        ; Environment publishes a complete expansion or branches to REJECT.
@PUBLISH@
        JP FINAL
REJECT:
        LD IX,H_CCP_VCANCEL
        CALL SERVICE
        JP TOP
FINAL:
        LD IX,H_NONEMPTY
        CALL SERVICE
        JP Z,TOP
        LD IX,H_CCP_ECHO
        CALL SERVICE
        JP Z,TOP
        LD IX,H_CN_NORMAL
        CALL SERVICE
        JP C,TOP
        LD IX,H_CCP_UPPER
        CALL SERVICE
        JP Z,TOP
        CALL CLASSIFY
        JR NZ,NORMAL
        CALL V_COMMAND
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF
        JP C,TOP
NORMAL: LD A,(CCP_DATA)
        CP ':'
        JR Z,LOADCOM
        CP '.'
        JR Z,LOADCOM
        LD IX,H_CCP_NAVIGATE
        CALL SERVICE
        JP C,TOP
        CALL CCP_CORE
        JP C,TOP
        LD DE,KEY
        LD C,6
        CALL CCP_WORD
        JR NZ,EXT
        LD IX,H_DIAGNOSTIC
        CALL SERVICE
        JR NZ,DAMAGED
        LD A,E
        OR A
        LD E,'-'
        JR Z,RESULT
        LD E,'+'
        JR RESULT
DAMAGED: LD E,'!'
RESULT: LD C,2
        CALL BDOS
        JP TOP
KEY:    DB 'B2STAT'
EXT:
        CALL STACKS
        JP C,TOP
        LD IX,H_RCMD
        CALL SERVICE
        JP C,TOP
        LD IX,H_CPX_DISPATCH
        CALL SERVICE
        JP C,TOP
LOADCOM:
        LD IX,H_CCP_LOAD
        CALL SERVICE
        JP NC,TOP
        LD IX,H_MP02
        CALL SERVICE
        JP TOP
