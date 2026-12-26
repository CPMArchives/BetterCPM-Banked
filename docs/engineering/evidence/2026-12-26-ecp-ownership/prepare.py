from pathlib import Path
import sys
auto=sys.argv[1]=='auto'
def edit(path,a,b):
    p=Path(path)
    s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
ctx='source/src/banked/ctx.mac'
# Only the editor seeds pending text here. Follow the relocated MC_NEXT return.
import subprocess
edit('shell/patch.py',"c[0x16c:0x16f]=bytes.fromhex('c3f73c')","c[0x16b:0x16f]=bytes.fromhex('00c3f73c')")
edit('shell/hook.mac','        CALL 04846H','''        JR NC,NO_TYPED
        CALL 0484FH
        SCF
        RET
NO_TYPED: CALL 04846H''')
subprocess.run(['z80asm','-fb','-ohook.bin','hook.mac'],cwd='shell',check=True)
edit(ctx,'EDITOR: LD HL,0400H','''        JP PENDING
PENDING: LD HL,0440H
        JR RESET
EDITOR: LD HL,0400H
RESET:''')
if auto:
    edit(ctx,'        JP PENDING','        JP PENDING\n        JP CHECK')
    edit(ctx,'        LD (LEVEL),A\n        RET\nACQUIRE','        LD (LEVEL),A\n        LD (EXPECTED),A\n        RET\nACQUIRE')
    p=Path(ctx)
    s=p.read_text()
    p.write_text(s[:s.index('        CP 3\n')]+'''        LD A,255
        RET
; Observe queue before the CCP consumes a record.
CHECK:  LD A,(0497CH)
        OR A
        RET Z
        LD B,A
        LD A,(EXPECTED)
        CP B
        JR Z,KEEP
        LD HL,LEVEL
        LD A,(HL)
        CP 2
        JR NC,DENY
        LD A,(LEFT)
        OR A
        JR Z,DENY
        DEC A
        LD (LEFT),A
        INC (HL)
KEEP:   LD A,B
        DEC A
        LD (EXPECTED),A
        LD A,B
        RET
DENY:   LD DE,REFUSE
        LD C,9
        CALL 5
        XOR A
        RET
REFUSE: DB 'Limit$'
EXPECTED: DB 0
'''+s[s.index('QUERY:'):])
    edit('source/src/ccp/ccp.mac','        LD      A,(LY_FCB+15)\n        OR      A\n        JR      Z,CS_DROP','        CALL 04852H\n        OR      A\n        JR      Z,CS_DROP')
    p=Path('trial.py')
    s=p.read_text()
    p.write_text(s[:s.index("subprocess.run(['cpmrm'")]+s[s.index('for key,lines'):])
    edit(ctx,"DB 13,10,'ECP budget',13,10,'$'","DB 13,10,'Limit',13,10,'$'")
    edit(ctx,'LD DE,REFUSE','LD DE,MSG')
    edit(ctx,"REFUSE: DB 'Limit$'\n",'')
    edit(ctx,'        LD A,(LEFT)\n        OR A\n        JR Z,DENY\n        DEC A\n        LD (LEFT),A\n        INC (HL)','        DEC HL\n        LD A,(HL)\n        OR A\n        JR Z,DENY\n        DEC (HL)\n        INC HL\n        INC (HL)')
