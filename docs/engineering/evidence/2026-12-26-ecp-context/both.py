from pathlib import Path
import subprocess
def edit(name,a,b):
 p=Path(name)
 s=p.read_text()
 assert s.count(a)==1,a
 p.write_text(s.replace(a,b))
edit('source/src/banked/ctx.mac','        INC (HL)\n        XOR A','''        LD A,(LEFT)
        OR A
        JR NZ,ADMIT
        LD A,254
        JR RESULT
ADMIT:  DEC A
        LD (LEFT),A
        INC (HL)
        XOR A''')
edit('aware.mac','        LD DE,CTX_MSG','''        CP 254
        LD DE,BUD_MSG
        JP Z,SU_ERROR
        LD DE,CTX_MSG''')
edit('aware.mac',"CTX_MSG: DB 'Script depth$'","BUD_MSG: DB 'Launch budget$'\nCTX_MSG: DB 'Script depth$'")
subprocess.run(['z80asm','-fb','-oaware.com','aware.mac'],check=True)
edit('trial.py',"    test('alpha','03RESOLVER>alpha','D2RESOLVER>BRAVO','E1RESOLVER>CHARLIE','Script depth',count=3)","""    test('alpha','03RESOLVER>alpha','D1RESOLVER>BRAVO','ECP budget',count=2)
    test('submit d1','D2RESOLVER>BRAVO','E0RESOLVER>CHARLIE','Script depth',count=2)
    test('ping;ping;ping;ping;submit two','40RESOLVER>ping','Launch budget',count=4)""")
edit('trial.py',"'D2RESOLVER>PING','D1RESOLVER>PING','D0RESOLVER>PING','ECP budget',count=4","'D1RESOLVER>PING','D0RESOLVER>PING','ECP budget',count=3")
edit('trial.py',"'D3RESOLVER>PING','D2RESOLVER>PING','DONE','41RESOLVER>ping'","'D2RESOLVER>PING','D1RESOLVER>PING','DONE','40RESOLVER>ping'")
