"""Adapt the assembled-source inputs of the automatic recovery experiment."""
from pathlib import Path
shell=Path('source/src/banked/shell')
p=shell/'overlay.mac'
s=p.read_text()
assert 'LD A,(011BAH)' in s
s=s.replace('JR Z,GEN','JP Z,04EF4H')
i=s.index('        JR Z,FRESH')
j=s.index('ABSENT:',i)
s=s[:i]+'''        JP Z,04EEEH
        JP 04EE3H
'''+s[j:]
s=s[:s.index('FRESH:  CALL')]+'''        JP 04EEEH
SELECT: CALL 04846H
'''+s[s.index('        LD A,B\n        CP 3'):]
p.write_text(s)
p=shell.parent/'session.inc'
p.write_text(p.read_text()+'''        DS 04EE3H-$,0
        LD HL,(048F9H)
        LD (048FDH),HL
        LD A,2
        LD (048FCH),A
        DS 04EEEH-$,0
        CALL 0484FH
        POP HL
        SCF
        RET
        DS 04EF4H-$,0
        CALL 04846H
        POP HL
        SCF
        RET
''')
p=Path('source/tools/banked_shells.py')
s=p.read_text().replace("HINIT=c['CCP_HINIT'], RESTORE=c['CCP_LURST']", "HINIT=0x16e2, RESTORE=0x16e8")
s=s.replace("    stub = assemble('reader'",'''    fault = """        ASEG
        ORG 016E2H
        CALL CANCEL
        JP 04ED0H
        CALL RESTORE
        XOR A
        LD (048FCH),A
        LD (ECPSTATE),A
        JP CANCEL
        END
"""
    recovery=builder.assemble('ecpfault',0x16e2,fault,CANCEL=c['CCP_VCANCEL'],
                              RESTORE=c['CCP_LURST'],ECPSTATE=builder.cancel_state)[0]
    builder.place('ecp-fault',0x16e2,0x1700,recovery)
    stub = assemble('reader' ''')
p.write_text(s)
