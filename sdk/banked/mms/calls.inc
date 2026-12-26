; Link after mms.inc. Discover before issuing requests. A=0, DE=version
; on success. FFh means unavailable or incompatible. Registers volatile.
MMS_DISCOVER:
        LD C,12
        CALL 5
        LD DE,022H
        OR A
        SBC HL,DE
        JR NZ,MXABS
        LD HL,5
        LD DE,MXVEC
        LD B,3
        CALL MXCMP
        JR NZ,MXABS
        LD HL,0FFF8H
        LD DE,MXSIG
        LD B,4
        CALL MXCMP
        JR NZ,MXABS
        LD C,180
        LD DE,04D53H
        LD HL,0
        CALL 5
        LD BC,04D4DH
        OR A
        SBC HL,BC
        JR NZ,MXABS
        LD A,D
        CP 1
        JR NZ,MXABS
        XOR A
        RET
MXABS:  LD A,255
        RET
MXCMP:  LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DJNZ MXCMP
        RET
MXVEC:  DB 0C3H
        DW MSGATE
MXSIG:  DB 66,67,80,66
; DE addresses the exact caller block. Tail jump preserves MAP continuation.
MMS_CALL:
        LD C,MSBDOS
        JP 5
; This code and the return path must be high. Never call through page zero.
MMS_RELEASE:
        LD BC,MSUNMAP*256+MSBDOS
        LD DE,0
        JP MSGATE
