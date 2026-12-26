"""Compose #63 with the manager generator at #58, in a fresh directory."""
from pathlib import Path
import os,sys,subprocess,shutil
here=Path(__file__).resolve().parent
prior=here.parent/'2026-12-26-ecp-shell-mms'
base,session=map(Path,sys.argv[1:3])
n=int(sys.argv[3])
def run(path,*args):
    subprocess.run([sys.executable,str(path),*map(str,args)],check=True)
run(prior/'stage.py',base,n)
run(prior/'testcase.py',base,n)
run(prior/'park.py')
def edit(name,a,b):
    p=Path(name)
    s=p.read_text()
    assert s.count(a)==1,(name,a)
    p.write_text(s.replace(a,b))
os.environ['SHELL_LAB']=str(Path.cwd())
os.chdir('shell')
shutil.copy(session.parent/'2026-12-26-shell-owner/owner.mac','.')
shutil.copy(session/'control.mac','.')
# Reuse the carrier and client generation. Keep the startup and CCP from #63.
s=(session/'session.py').read_text().split("p=Path('run.py')")[0]
exec(s)
if n==3:
    edit('one.mac','INDEX:  LD A,2','INDEX:  LD A,16')
    p=Path('one.mac')
    s=p.read_text()
    p.write_text(s[:s.index('; Every eighth')]+"""PACK:   ADD A,128
        LD L,A
        LD A,D
        OR A
        JR Z,PLAIN
        LD (HL),E
PLAIN:  LD L,(HL)
        RET
"""+s[s.index('        DS 308'):])
else:
    for a,b in [('INDEX:  LD A,2','INDEX:  LD A,6'),('ADD A,36','ADD A,35'),('CP 37','CP 36'),
                ('DS 308','DS 335')]:
        edit('one.mac',a,b)
    p=Path('one.mac')
    s=p.read_text()
    p.write_text(s[:s.index('        CP 134')]+'''        CP 134
        JR Z,BUMP
        CP 135
        JR NZ,OLD
        JR SHOW
BUMP:   LD L,4
        INC (HL)
SHOW:   LD L,4
VALUE:  LD L,(HL)
        RET
'''+s[s.index('OLD:    CP 128'):])
    p=Path('one.mac')
    p.write_text(p.read_text().replace('CP 72','CP 70'))
    edit('manager.mac','LD L,128','LD L,155')
    edit('build.py','def record(name,depth):','def logical(name,depth):')
    edit('build.py','def put(data):',"""def record(name,depth):
    raw=logical(name,depth)
    assert len(raw)==36 and max(raw[:8])<128
    packed=bytes(c|(((raw[-1]>>i)&1)<<7) for i,c in enumerate(raw[:8]))+raw[8:-1]
    assert bytes(x&127 for x in packed[:8])+packed[8:]+bytes([sum((c>>7)<<i for i,c in enumerate(packed[:8]))])==raw
    return packed
def put(data):""")
    edit('build.py','put(bytes(35))','put(bytes(34))')
# Read low session byte for the scripted clients (all sequences below 256).
edit('one.mac','        CP 134','''        CP 136
        JR NZ,CB
        LD L,2
        LD L,(HL)
        RET
CB:     CP 134''')
edit('build.py','for name in [\'FIRST\'',"""def current(action):
    emit('LD E,136','CALL GATE','LD H,0')
    if action==1:emit('INC HL')
    emit('LD (PACKET+2),HL','LD HL,14723','LD (PACKET),HL','LD A,'+str(action),'LD (PACKET+4),A')
    mgmt(7)
for name in ['FIRST'""")
edit('build.py','if depth==1:owner(4,1)','if depth==1:current(1)')
edit('build.py','if depth==1:owner(4,2)','if depth==1:current(2)')
edit('build.py',"""        op(135,3)
        op(0,253)
        say('STALE REFUSED CALLBACK 3')""","""        emit('LD E,135','CALL GATE','LD A,L','LD (EXPECT+1),A','LD E,136','CALL GATE','LD A,L','DEC A','EXPECT: CP 0','JP NZ,FAIL')
        callback(6,False)
        op(0,253)
        say('STALE REFUSED CALLBACK OK')""")
if n==4:
    edit('one.mac','        LD (HL),0\n        DEC L\n        RES 4,(HL)\n        INC (HL)\n        INC D','        XOR A\n        LD (HL),A\n        DEC L\n        INC D\n        LD (HL),D')
    edit('one.mac','        LD (HL),A\n        JR ZERO\nLO:     OR (HL)\n        LD (HL),A','        JR SAVE\nLO:     OR (HL)\nSAVE:   LD (HL),A')
    edit('one.mac','        SRL A\n        SRL A\n        SRL A','        RRCA\n        RRCA\n        RRCA\n        AND 31')
    edit('one.mac','        LD L,2\n        LD L,(HL)\n        RET','        LD L,2\n        JR VALUE')
    edit('one.mac','        RES 5,(HL)\n        DEC (HL)\n        DEC D','        DEC D\n        LD (HL),D')
# Interruptions. All test transfers happen by JP 0, including abandoned returns.
edit('build.py','for name,ident,depth,line in',"""for name in ['PART','HEAL','NOACK','CUT','GAPOUT','REPAIR']:
    start()
    lookup('FR')
    if name=='PART':
        owner(4,1)
        op(129,0)
        put(b'PART')
    if name=='HEAL':
        owner(3,2,False)
        owner(4,2)
        owner(4,2)
        op(0,0)
        op(128,0)
    if name=='NOACK':
        emit('LD A,(80H)','OR A','JP NZ,SKIP')
        owner(5,1)
        op(129,0)
        put(record('NOACK',1))
        op(130,1)
        say('FRAME READY')
        emit('JP 0','SKIP:')
    if name=='CUT':
        owner(5,2)
        owner(5,2)
        op(0,0)
        op(128,0)
    if name=='GAPOUT':
        owner(6,1)
        op(129,0)
        put(record('GAPOUT',1))
        op(130,1)
        op(132,1)
        op(131,0)
    if name=='REPAIR':
        owner(6,2)
        owner(6,2)
        op(0,0)
        op(128,0)
    say(name+' CHECKED')
    finish(name)
for name,ident,depth,line in""")
edit('build.py',"'LD A,L','DEC A','EXPECT: CP 0'","'LD A,L','SUB 4','EXPECT: CP 0'")
for path in Path('.').glob('*.RSX'):path.unlink()
run('build.py')
os.chdir('..')
p=Path('install.py')
s=p.read_text()
overlay=Path('shell/patch.py').read_text()
marker='    assert len(overlay)'
p.write_text(s[:s.index(marker)]+overlay[overlay.index(marker):])
if n==4:
    edit('copy.mac','        CP 32','        AND 127\n        CP 32')
    # The packed line reader already guarantees seven-bit text.
    for path in ['acquire.mac','park.mac']:
        edit(path,'04EE0H','04EE2H')
    for name in ['copy','acquire','park']:
        subprocess.run(['z80asm','-fb','-o'+name+'.bin',name+'.mac'],check=True)
    assert len(Path('copy.bin').read_bytes())<=60
edit('run.py',"'PACK.COM']", "'PACK.COM','PLAIN.RSX','TEST.COM']+'FIRST NEXT DROP LAST FREE AGAIN PART HEAL NOACK CUT GAPOUT REPAIR'.split()")
edit('run.py',"    cpm(str(P/'shell'/name)", "    if '.' not in name:name+='.COM'\n    cpm(str(P/'shell'/name)")
edit('run.py',"    test('pack','PACK PASS')","""    test('pack','PACK PASS')
    def busy():test('rsx unload xone','RSX rejected')
    def step(name):test(name,name.upper()+' CHECKED')
    for name in ('first','next','drop','last','free','part','heal','noack','cut','gapout','repair'):
        step(name)
        if name in ('first','next','last','part','noack','gapout'):busy()
    test('empty','EMPTY PASS')
    test('ping','03RESOLVER>ping',count=1)""")
edit('run.py',"    test('ping','03RESOLVER>ping','OK',count=1)","""    test('rsx load one','RSX updated')
    step('again')
    test('rsx unload xone','RSX updated')
    test('rsx load plain','RSX updated')
    test('test','ORDINARY COPY PASS')
    test('rsx unload xtst','RSX updated')
    test('ping','03RESOLVER>ping','OK',count=1)""")
