; Key normalization, query, update planning and traversal are private.
VA_KEY:
        PUSH HL
        PUSH BC
        LD HL,(V_TOKEN)
        LD B,C
        LD A,C
        LD (V_KLEN),A
        CALL V_IDENT
        POP BC
        POP HL
        JP C,VA_INVALID
        LD A,B
        OR A
        JR Z,VA_QUERY
        LD A,(HL)
        CP '='
        JR Z,VA_SET
        CALL CCP_PSKIP
        JP NZ,VA_INVALID
VA_QUERY:
        CALL V_FIND
        LD (V_SLOT),HL
        LD (V_FOUND),A
        LD DE,V_MUNDEF
        JP Z,VA_ERROR
        IF V_ALIASES EQ 1
        CALL V_VISIBLE
        JP Z,VA_ERROR
        ENDIF
        LD A,(V_DELETE)
        OR A
        JR NZ,VA_EDIT
        CALL V_PRINT
        SCF
        RET
VA_SET:
        LD A,(V_DELETE)
        OR A
        JP NZ,VA_INVALID
        INC HL
        DEC B
        PUSH HL
        LD DE,CCP_RAW-CCP_DATA
        ADD HL,DE
        LD (V_VALUE),HL
        POP HL
        LD A,B
        LD (V_VLEN),A
        IF V_ALIASES EQ 1
        LD A,(V_KIND)
        OR A
        JR Z,VS_PLAIN
        PUSH HL
        PUSH BC
        LD HL,(V_VALUE)
        CALL V_ALIASOK
        POP BC
        POP HL
        JP C,VA_INVALID
VS_PLAIN:
        ENDIF
        LD A,B
        OR A
        JR Z,VS_OK
VS_CHAR:
        LD A,(HL)
        CP 32
        JP C,VA_INVALID
        CP 127
        JP NC,VA_INVALID
        INC HL
        DJNZ VS_CHAR
VS_OK:
        CALL V_FIND
        LD (V_SLOT),HL
        LD (V_FOUND),A
VA_EDIT:
        LD HL,(V_SLOT)
        LD DE,(V_FIRST)
        OR A
        SBC HL,DE
        LD (V_PREFIX),HL
        LD A,(V_FOUND)
        OR A
        LD HL,(V_SLOT)
        CALL NZ,V_ADVANCE
        LD (V_SUFFIX),HL
        EX DE,HL
        LD HL,(V_END)
        OR A
        SBC HL,DE
        LD (V_TAIL),HL
        LD DE,(V_PREFIX)
        ADD HL,DE
        LD A,(V_DELETE)
        OR A
        JR NZ,VA_SIZE
        LD A,(V_KLEN)
        LD E,A
        LD A,(V_VLEN)
        ADD A,E
        ADD A,2
        LD E,A
        LD D,0
        ADD HL,DE
VA_SIZE:
        LD (V_USED),HL
        INC HL
        INC HL
        EX DE,HL
        LD HL,(V_CAP)
        OR A
        SBC HL,DE
        LD DE,V_MFULL
        JP C,VA_ERROR
        LD HL,(V_SUFFIX)
        LD (FROM),HL
        LD DE,(V_FIRST)
        LD HL,(V_USED)
        LD (V_SUFFIX),HL
        ADD HL,DE
        LD DE,(V_TAIL)
        OR A
        SBC HL,DE
        LD (DEST),HL
        LD A,(V_KIND)
        LD HL,V_VLEN
        OR (HL)
        LD (V_PREFIX),A
        LD A,(V_DELETE)
        LD (V_PREFIX+1),A
        LD HL,V_VALUE
        LD BC,6
        CALL PUT0
        LD HL,(FROM)
        LD DE,(DEST)
        LD BC,(V_TAIL)
        LD IX,H_SPLICE
        JP SERVICE
FROM:   DW 0
DEST:   DW 0
VA_LIST:
        LD HL,(V_FIRST)
VL_NEXT:
        LD DE,(V_END)
        OR A
        SBC HL,DE
        ADD HL,DE
        JR Z,VL_DONE
        PUSH HL
        CALL V_PRINT
        POP HL
        CALL V_ADVANCE
        JR VL_NEXT
VL_DONE:
        SCF
        RET
