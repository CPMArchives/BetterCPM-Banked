# Use otherwise idle serialized STAGE within DATA0 for query/ALLOC scratch.
s=s[:s.index('SCOUNT: DB 0')]+'''SCOUNT EQU STAGE
SSKIP EQU STAGE+1
SPAGE EQU STAGE+3
SPOS EQU STAGE+5
SPTR EQU STAGE+7
SLOW EQU STAGE+9
SFLAG EQU STAGE+11
SBOUND EQU STAGE+12
SRUNS EQU STAGE+14
'''+s[s.index('TEMPLATE:'):]
s=s.replace('SEEN:   DW 0','SEEN EQU STAGE+78')
s=s.replace('''        JR C,SYES
        LD A,1
        OR A
        RET
SYES:
        LD A,L
        LD (SCOUNT),A
        XOR A''','''        LD A,L
        LD (SCOUNT),A
        SBC A,A
        INC A''')
s=s.replace('PLAN:   LD (SSKIP),HL','''PLAN:   LD (SSKIP),HL
        LD DE,(FREEU)
        OR A
        SBC HL,DE
        LD (SBOUND),HL''')
s=s.replace('''        LD HL,(SPOS)
        OR A
        SBC HL,DE''','''        LD HL,(SBOUND)
        ADD HL,DE
        LD (SBOUND),HL
        LD HL,(SPOS)
        OR A
        SBC HL,DE''')
s=s.replace('''        LD A,(HL)
        CP 64
        JP NZ,SPREAD
        CALL SPEND''','''        LD HL,(SBOUND)
        ADD HL,DE
        LD BC,(SPOS)
        OR A
        SBC HL,BC
        JP NZ,SPREAD
        LD (SPOS),HL
        LD BC,(SBOUND)
        OR A
        SBC HL,BC
        EX DE,HL
        CALL SPEND''')
