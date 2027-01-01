; Commit a complete expanded line. Carry cancels. An unchanged line is already in the host.
        CALL EXPIN
        CALL V_EXPAND
        IF ROMWBW EQ 1
        CALL POLLIRQ
        ENDIF
        JR C,REJECT
        LD A,(CHANGED)
        OR A
        JR Z,FINAL
        LD HL,CCP_COUNT
        LD A,(HL)
        INC A
        LD C,A
        LD B,0
        CALL PUT0
