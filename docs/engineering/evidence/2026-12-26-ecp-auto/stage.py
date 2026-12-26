"""Combine the hybrid study with the isolated native shell candidate."""
from pathlib import Path
import sys,shutil,os,subprocess
base,native=map(Path,sys.argv[1:3])
depth=int(sys.argv[3])
assert depth in (3,4)
root=Path('source')
shutil.copytree(base/'source',root,symlinks=True)
for name in ['inputs','aware.com','stock.com','build.py','link.py','on.mac','off.mac','dma.mac','probe.mac']:
    if name=='inputs':Path(name).symlink_to(base/name)
    else:shutil.copy(base/name,name)
for name in ('src/banked/shell','sdk/banked/shell','tools/shell13'):
    shutil.copytree(native/name,root/name)
shutil.copy(native/'tools/banked_shells.py',root/'tools')
def edit(file,a,b):
    p=root/file
    s=p.read_text()
    assert s.count(a)==1,(file,a)
    p.write_text(s.replace(a,b))
edit('tools/build_banked_modules.py',"        if name in ('startup-log', 'stat'):", """        if name == 'rsx-leaf':
            import banked_shells
            source = banked_shells.manager((base.BANK/'rsx-leaf.mac').read_text())
        if name in ('startup-log', 'stat'):""")
edit('tools/build_banked.py',"        ccp_checks = {'ccp-check.inc': '        JP NZ,FAIL',", """        import banked_shells
        self.shell_labels=self.ecp_symbols
        banked_shells.link(self,k,g,reader)
        ccp_checks = {'ccp-check.inc': '        JP NZ,FAIL',""")
edit('src/ccp/ccp.mac','CCP_LEOF:                               ; finish transient filename parse\n        LD      A,(CCP_CMDLEN)','CCP_LEOF: CALL 011BBH')
# Carry set at CR_INTER indicates a queued segment. The overlay returns
# directly to the caller for this path, skipping the interactive editor.
p=root/'src/banked/session.inc'
p.write_text(p.read_text().split('        JR NC,HYEDITOR')[0]+'''        LD A,0
        ADC A,0
        LD (048FFH),A
        CALL 011B8H
        JP 01F6FH
        DS 04ED0H-$,0
HYINIT: XOR A
        LD (048FCH),A
        CALL 04840H
        JP 02490H
        DS 04EE0H-$,0
        DS 3,0
''')
edit('src/banked/ctx.mac','        JR NZ,BATCH\n        LD (LEVEL),A','        JR NZ,BATCH\n        JP 07F3H')
edit('tools/banked_shells.py',"    c = builder.shell_labels","""    c = builder.shell_labels
    assert c['CCP_HINIT']==0x2490
    builder.place('ecp-level',0x7f3,0x800,bytes.fromhex('3af848fe80c8af32fa48c9'))""")
p=root/'src/banked/shell/overlay.mac'
s=p.read_text().replace('JP NZ,HINIT','JP NZ,ABSENT').replace('JP Z,HINIT','JP Z,04ED0H').replace('JP HINIT','JP 04ED0H')
s=s.replace('INPUT:  CALL LOOK','''INPUT:  LD A,(048FFH)
        OR A
        JR Z,NORMAL
        LD A,(048FCH)
        DEC A
        JR Z,GEN
NORMAL: CALL LOOK''')
s=s.replace('        CP 3\n        JP Z,04ED0H','''        LD B,A
        LD A,(048FFH)
        OR A
        JR Z,SELECT
        LD A,B
        CP 2
        JR NZ,TYPED
        CALL KEY
        JR Z,FRESH
        LD HL,(048F9H)
        LD (048FDH),HL
        LD A,2
        LD (048FCH),A
        JR FRESH
ABSENT: LD A,(048FFH)
        OR A
        JP Z,04ED0H
TYPED:  XOR A
        LD (048FCH),A
FRESH:  CALL 0484FH
        JR READY
GEN:    CALL 04846H
READY:  POP HL
        SCF
        RET
SELECT: LD A,B
        LD B,A
        CALL 04846H
        LD A,B
        CP 3
        JP Z,04ED0H''')
s=s.replace('LINE:   LD A,126','''LINE:   CALL KEY
        JR NZ,NEWLINE
        LD HL,(048FDH)
        LD (048F9H),HL
        XOR A
        LD (048FBH),A
NEWLINE: LD A,1
        LD (048FCH),A
        LD A,126''')
s=s.replace('REQUEST: DB','''KEY:    LD A,(048FCH)
        XOR 2
        LD D,A
        LD HL,04EE0H
        LD E,139
KLOOP:  LD A,E
        CALL GET
        LD B,A
        XOR (HL)
        OR D
        LD D,A
        LD (HL),B
        INC HL
        INC E
        LD A,E
        CP 142
        JR NZ,KLOOP
        LD A,D
        OR A
        RET
REQUEST: DB''')
p.write_text(s)
if depth==4:
    # 16 + 4 * (10 + 17) = 124. The line buffer and length stay fixed.
    p=root/'src/banked/shell/service.mac'
    s=p.read_text()
    s=s[:s.index('        ADD A,A')]+'''        ADD A,A
        ADD A,D
        LD B,A
        ADD A,A
        ADD A,A
        ADD A,A
        ADD A,B
'''+s[s.index('        ADD A,16'):]
    for a,b in [('CP 4\n        JR NC,CLEAR','CP 5\n        JR NC,CLEAR'),('CP 3\n        JR NC,FAIL','CP 4\n        JR NC,FAIL'),('SUB 36','SUB 27'),('SUB 37','SUB 28'),('CP 37','CP 28'),('SUB 26','SUB 17'),('LD B,26','LD B,17'),('CP 52','CP 34')]:
        assert a in s,a
        s=s.replace(a,b)
    p.write_text(s)
    edit('src/banked/shell/overlay.mac','CP 4\n        JR NC,ABORT','CP 5\n        JR NC,ABORT')
    p=root/'sdk/banked/shell/shell.inc'
    p.write_text(p.read_text().replace('LD B,26','LD B,17').replace('DS 26,0','DS 17,0'))
