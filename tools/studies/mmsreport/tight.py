# No change to STAGE use. Remove dead batch flag and unused word.
edit('AFTER: DW 0\n','')
edit('BATCH:  DB 0\n','')
edit('        XOR A\n        LD (BATCH),A\n','')
edit('        LD (BATCH),A\n','')
# Share recent-descriptor update between issuance and successful slow lookup.
block='''        LD (RECENT),IY
        LD A,(DP)
        LD (LASTPAGE),A
'''
edit(block+'        CALL MARKD','        CALL REMEMBER\n        CALL MARKD')
edit(block,'REMEMBER: LD (RECENT),IY\n        LD A,(DP)\n        LD (LASTPAGE),A\n')
# Twice the length is 256*BC + 2*TAIL - 256, divided by two below.
section('MSEND:', 'STORELEN:', '''MSEND:  LD A,(TAIL)
        ADD A,A
        LD L,A
        LD A,C
        ADC A,255
        LD H,A
        LD A,B
        ADC A,255
        SRL A
        RR H
        RR L
''')
