"""Run in the disposable ECP coexistence lab after building shell fixtures."""
from pathlib import Path
source=Path('run.py').read_text()
head=source[:source.index("for name in ['ecp'")]
head+="""def guest(name,body):
    (w/'client.mac').write_text('        ASEG\\n        ORG 100H\\n'+body+'\\n        END\\n')
    subprocess.run(['z80asm','-fb','-o'+name+'.com','client.mac'],cwd=w,check=True)
    cpm(name+'.com','0:'+name+'.com')
guest('on','        LD DE,1\\n        LD C,238\\n        JP 5')
"""
head+="""
body='''        LD DE,MARK
        LD C,9
        CALL 5
        LD A,(81H)
        AND 05FH
'''
cases=['ECHO SHOULDSTOP','ECHO FIRST','ECHO LEFT;ECHO RIGHT','%DOC%','RENAMEIT','ECHO BEFORE','SUBMIT NEXT','ECHO SHOULDSTOP']
for i,cmd in enumerate(cases):
    body+=f"        CP '{chr(65+i)}'\\n        LD DE,P{i}\\n        JP Z,REPLY\\n"
body+='''        RET
REPLY:  LD C,238
        CALL 5
        OR A
        JR NZ,FAIL
        LD A,(81H)
        AND 05FH
        CP 'A'
        JR Z,ABORT
        CP 'H'
        JR Z,ABORT
        CP 'B'
        RET NZ
        LD DE,P5
        LD C,238
        CALL 5
        INC A
        JR NZ,FAIL
        LD DE,REFUSED
        LD C,9
        JP 5
ABORT:  LD DE,04253H
        LD C,245
        CALL 5
        JP 0
FAIL:   LD DE,ERR
        LD C,9
        JP 5
MARK:   DB 'HIT!',13,10,'$'
REFUSED: DB 'SECOND REFUSED',13,10,'$'
ERR:    DB 'FAILED!',13,10,'$'
'''
for i,cmd in enumerate(cases):
    body+=f"P{i}: DB {len(cmd)},'{cmd}'\\n"
guest('ecp',body+'        DS 128,0')
for name,line in [('stop','ABORTME'),('next','BETA')]:
    (w/name).write_bytes((line+'\\r\\nECHO ENDSTREAM\\r\\n\\x1a').encode())
    cpm(name,'0:'+name+'.sub')
"""
head+=source[source.index("if platform=='romwbw':"):source.index('    def test(')]
head+="""
    for cmd in ['on','beta','combo;echo QUEUED','var doc=ECHO EXPANDED','delta','alias renameit=ECHO ALIASED','enter','submit stop','gogo','beta']:
        t.type_command(cmd)
        t.expect(PROMPT,60)
    assert b'FAILED!' not in t.data
finally:
    t.close()
    data=t.data
    lines=[s.rstrip(b'\\r').split(b'\\r')[-1].rstrip() for s in data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\\n')]
    Path(platform+str(k)+'.audit').write_bytes(b'\\n'.join(s for s in lines if s)+b'\\n')
"""
exec(compile(head,'audit','exec'))
