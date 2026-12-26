"""Associate the saved pair with one admission and one session."""
from pathlib import Path
import subprocess
p=Path('shell/one.mac')
s=p.read_text()
s=s[:s.index('        CP 136')]+'''        CP 136
        JR NZ,CB
        LD L,2
        LD A,(HL)
        INC L
        LD H,(HL)
        LD L,A
        RET
CB:     CP 135
        JR Z,SHOW
        CP 134
        JR NZ,OLD
        LD L,4
        INC (HL)
SHOW:   LD L,4
        LD L,(HL)
        RET
'''+s[s.index('OLD:    CP 128'):]
p.write_text(s)
def asm(name,source):
    p=Path(name+'.mac')
    p.write_text('        ASEG\n'+source+'        END\n')
    subprocess.run(['z80asm','-fb','-o'+name+'.bin',str(p)],check=True)
def run(*args):
    subprocess.run(args,cwd='shell',check=True)
run('z80asm','-fb','-oone.bin','one.mac')
Path('shell/ONE.RSX').unlink()
run('python3','../repo/sdk/banked/leaf.py','pack','ONE','XONE','one.bin','ONE.RSX','--large','--caps','32768','--fixup','1')
asm('restore','''        ORG 016E2H
        PUSH AF
        LD A,(048FCH)
        CP 2
        JR NZ,DONE
        CALL 011B5H
        JR NZ,DONE
        LD HL,(048FDH)
        LD (048F9H),HL
        XOR A
        LD (048FBH),A
DONE:   POP AF
        RET
''')
asm('identity','''        ORG 011B5H
        LD E,136
        CALL 0526H
        RET NZ
        LD A,(0527H)
        LD DE,(TAG)
        CP E
        RET NZ
        LD DE,(SEQ)
        OR A
        SBC HL,DE
        RET
TAG:    DB 0
SEQ:    DW 0
''')
# Store the key next to the comparison code, out of the CCP workspace.
tag=0x11b5+Path('identity.bin').stat().st_size-3
line=0x4ee2 if Path('copy.bin').stat().st_size==60 else 0x4ee0
asm('park',f'''        ORG 07C2H
        LD A,(048FCH)
        DEC A
        JP Z,04846H
        LD DE,{line}
        CALL 0500H
        JR NZ,CLEAR
        LD A,(048FCH)
        OR A
        JR Z,FRESH
        CALL 011B5H
        JR Z,OUT
        XOR A
        LD (048FCH),A
FRESH:  LD E,0
        CALL 0526H
        JR NZ,OUT
        BIT 7,L
        JP NZ,{tag+3}
CLEAR:  XOR A
        LD (048FCH),A
OUT:    JP 0484FH
''')
asm('save',f'''        ORG {tag+3}
        LD E,136
        CALL 0526H
        JP NZ,0484FH
        LD ({tag+1}),HL
        LD A,(0527H)
        LD ({tag}),A
        LD HL,(048F9H)
        LD (048FDH),HL
        LD A,2
        LD (048FCH),A
        JP 0484FH
''')
assert tag+3+Path('save.bin').stat().st_size<=0x1200
p=Path('install.py')
p.write_text(p.read_text().replace('    place(0x500,look)',"""    place(0x11b5,Path('identity.bin').read_bytes()+Path('save.bin').read_bytes())
    place(0x500,look)"""))
