        LD HL,CCP_PBUF
        LD DE,(CCP_TADDR)
        LD A,(CCP_PLEN)
        LD C,A
        CALL MONPUT
        RET Z
