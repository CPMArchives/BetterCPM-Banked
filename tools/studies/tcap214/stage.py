from pathlib import Path
import shutil
import sys
w=Path(sys.argv[1])
w.mkdir()
for n in ('src','tools','metadata','sdk','third_party/ted','profiles','docs/user','specifications'): shutil.copytree(n,w/n,dirs_exist_ok=True)
p=w/'src/banked/monitor-switch.mac'
s=p.read_text().replace('INSTALL: JR DENY',"""INSTALL: LD A,D
        CP 84
        JR NZ,DENY
        LD A,E
        CP 2
        JR NZ,TEST
        LD (OWN),A
        XOR A
        LD (WORK),A
        RET
TEST:   LD A,(OWN)
        OR A
        JR Z,DENY
        LD A,E
        CP 3
        JR NZ,BODY
        XOR A
        LD (OWN),A
        RET
BODY:
"""+Path('tools/studies/tcap214/body.inc').read_text()+"""OWN:    DB 0
WORK:   DB 0""")
p.write_text(s)
