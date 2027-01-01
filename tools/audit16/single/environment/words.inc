; Shared lexical operations. No command state or bank switching.
CCP_WORD:
        LD      HL,CCP_DATA
        LD      A,(CCP_COUNT)
CCP_MATCH:
        SUB     C
        RET     C                       ; shorter than keyword, hence NZ
        LD      B,A
CCP_WLOOP:
        LD      A,(DE)
        XOR     (HL)
        AND     0DFH                    ; ignore ASCII case on keyword only
        RET     NZ
        INC     HL
        INC     DE
        DEC     C
        JR      NZ,CCP_WLOOP
        LD      A,B
        OR      A
        RET     Z
        LD      A,(HL)
        CP      ' '
        RET

CCP_PSKIP:                              ; skip spaces in command parser
        LD      A,B
        OR      A
        RET     Z
        LD      A,(HL)
        CP      ' '
        RET     NZ
        INC     HL
        DEC     B
        JR      CCP_PSKIP
