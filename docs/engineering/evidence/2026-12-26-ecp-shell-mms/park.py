"""Second fixture, preserving a waiting shell across independently typed siblings."""
from pathlib import Path
import subprocess
def asm(name,source):
    Path(name+'.mac').write_text('        ASEG\n'+source+'        END\n')
    subprocess.run(['z80asm','-fb','-o'+name+'.bin','-l'+name+'.lst',name+'.mac'],check=True)
    print(name,len(Path(name+'.bin').read_bytes()))
asm('park','''        ORG 07C2H
        LD A,(048FCH)
        OR A
        JR Z,CHECK
        DEC A
        JP Z,04846H
        JP 0484FH
CHECK:  LD DE,04EE0H
        CALL 0500H
        JP NZ,0484FH
        LD E,0
        CALL 0526H
        JP NZ,0484FH
        BIT 7,L
        JP Z,0484FH
        LD HL,(048F9H)
        LD (048FDH),HL
        LD A,2
        LD (048FCH),A
        JP 0484FH
''')
asm('restore','''        ORG 016E2H
        PUSH AF
        LD A,(048FCH)
        CP 2
        JR NZ,DONE
        LD HL,(048FDH)
        LD (048F9H),HL
        XOR A
        LD (048FBH),A
DONE:   POP AF
        RET
''')
asm('level','''        ORG 007F3H
        LD A,(048F8H)
        CP 128
        RET Z
        XOR A
        LD (048FAH),A
        RET
''')
s=Path('acquire.mac').read_text().split('        ASEG\n')[1].split('        END')[0]
asm('acquire',s.replace('CALL 04EF4H','CALL 07C2H').replace('        SUB 129','        CALL 016E2H\n        SUB 129'))
p=Path('install.py')
s=p.read_text().replace("    place(0x500,look)","""    for name,start,limit in [('park',0x7c2,0x7f3),('restore',0x16e2,0x1700),('level',0x7f3,0x800)]:
        code=Path(name+'.bin').read_bytes()
        assert start+len(code)<=limit
        place(start,code)
    place(0x487b,bytes.fromhex('c3f307'),bytes.fromhex('32fa48'))
    place(0x500,look)""")
p.write_text(s)
p=Path('run.py')
s=p.read_text().replace("for key,lines in [","for key,lines in [('nest',['JNEST']),('spent',['PING','JNEST']),")
s=s.replace("    test('empty','EMPTY PASS')","""    zero=[p.replace('1'+name+' VERIFIED','0'+name+' VERIFIED') for p,name in zip(pops,reversed(names))]
    test('submit nest','D2RESOLVER>JNEST',*saves,'91RESOLVER>runmax',big,'F REPORT ','90RESOLVER>ping',*zero,count=3)
    test('submit spent','D2RESOLVER>PING','D1RESOLVER>JNEST',*saves,'90RESOLVER>runmax',big,'F REPORT ','ECP budget',*zero,count=3)
    test('jnest;echo TYPED;echo SECOND','03RESOLVER>jnest',saves[0],'> TYPED','> SECOND',*saves[1:],'82RESOLVER>runmax',big,'81RESOLVER>ping',*pops,count=3)
    test('empty','EMPTY PASS')""").replace('len(packets)==3','len(packets)==6')
p.write_text(s)
