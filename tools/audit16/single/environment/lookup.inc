; HL/B input name. C flag reports invalid, Z absent. On success HL/B names host text and C holds marked length.
LOOKUP0:
        CALL V_IDENT
        RET C
        CALL V_FIND
        RET Z
        CALL V_TEXT
        LD A,1
        OR A
        RET
