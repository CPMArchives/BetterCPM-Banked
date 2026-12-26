"""Run in a disposable three-level source directory after three.py."""
from pathlib import Path
import sys
C=sys.argv[1]=='C'
assert sys.argv[1] in ('B','C')
if C:
    Path('manager.mac').write_text(Path('owner.mac').read_text())
    p=Path('patch.py')
    s=p.read_text()
    p.write_text(s[:s.index('    assert len(overlay)')]+"""    assert len(overlay)==131 and overlay.count(b'\\xcd\\xab')==1
    b[0x80:0x103]=overlay.replace(b'\\xcd\\xab',bytes(b[0xc2:0xc4]))
"""+s[s.index('    disk[rec+913:'):])
else:
    p=Path('one.mac')
    s=p.read_text().replace('        CP 128\n','''        CP 134
        JR C,OLD
        CP 137
        JR NC,OLD
        LD L,2
        CP 134
        JR Z,FLAG
        SUB 135
        LD (HL),A
FLAG:   LD L,(HL)
        RET
OLD:    CP 128
''',1)
    p.write_text(s)
p=Path('build.py')
s=p.read_text()
i=s.index('for name,ident')
s=s[:i]+f'C={C}\n'+"""
def acquire():
    mgmt(5 if C else 3)
    if not C:op(136,1)
def drop():
    if C:mgmt(6)
    else:
        op(135,0)
        mgmt(4)
def clean():
    op(133,0)
    if C:mgmt(6)
    else:
        emit('LD E,134','CALL GATE','LD A,L','OR A','JR Z,CLEANED')
        drop()
        emit('CLEANED:')
for name in ['EXTRA','FREE','BEGIN','GAPIN','GAPOUT','CLEAN','PART','NOACK']:
    start()
    lookup('FR')
    if name=='EXTRA':mgmt(3)
    elif name=='FREE':mgmt(4)
    elif name=='GAPIN':mgmt(5 if C else 3)
    elif name=='GAPOUT':
        acquire()
        if not C:op(135,0)
    elif name=='CLEAN':clean()
    else:
        acquire()
        if name in ('PART','NOACK'):
            op(129,0)
            put(record('NOACK',1))
            op(130,1)
            if name=='PART':op(193,65)
    say(name+' OK')
    finish(name)
    if name=='NOACK':
        p=Path('NOACK.mac')
        p.write_text(p.read_text().replace('ORG 100H','ORG 100H\\n        LD A,(80H)\\n        OR A\\n        JR Z,FRESH\\n        LD DE,NOTE\\n        LD C,9\\n        CALL 5\\n        JP 0\\nNOTE: DB '+repr('UNCLAIMED')+',13,10,36\\nFRESH:'))
        assemble(name,'NOACK.COM')
"""+s[i:]
s=s.replace('if depth==1:mgmt(3)','if depth==1:acquire()').replace('if depth==1:mgmt(4)','if depth==1:drop()')
s=s.replace("say('ORDINARY COPY PASS')","""mgmt(5)
mgmt(6)
say('ORDINARY COPY PASS')""")
p.write_text(s)
p=Path('run.py')
s=p.read_text().replace("'PACK.COM']","'PACK.COM','EXTRA.COM','FREE.COM','BEGIN.COM','GAPIN.COM','GAPOUT.COM','CLEAN.COM','PART.COM','NOACK.COM']")
s=s[:s.index('    suite=')]+f'    C={C}\n'+"""    load=('rsx load one',['RSX updated'])
    busy=('rsx unload xone',['RSX rejected'])
    unload=('rsx unload xone',['RSX updated'])
    def call(n):return (n,[n.upper()+' OK'])
    clean=call('clean')
    suite=[ver,load,call('begin'),busy,clean,clean,unload]
    for gap in ['gapin','gapout']:
        suite.extend([load,call(gap),busy,clean,clean])
        if not C:suite.extend([busy,call('free')])
        suite.append(unload)
    suite.extend([load,call('extra'),call('begin'),clean,clean,busy,call('free'),unload,
        load,('noack',['NOACK OK','UNCLAIMED']),clean,clean,('empty',['EMPTY PASS']),
        call('part'),clean,clean,('empty',['EMPTY PASS']),
        ('menu;rsx unload xone',[chain[0],'RSX rejected',*chain[1:]]),unload,
        ('rsx load plain',['RSX updated']),('test',['ORDINARY COPY PASS']),
        ('rsx unload xtst',['RSX updated']),(big,[bigmark]),ver])
"""+s[s.index('    for cmd,markers'):]
s=s[:s.index("    assert t.data.count")]+"""    assert t.data.count(b'CLEAN OK')==12
    assert t.data.count(b'UNCLAIMED')==1
    assert t.data.count(b'VERIFIED 36 POP')==3
    assert t.data.count(bigmark.encode())==2
    assert t.data.count(b'RSX rejected')==(5 if C else 7)
"""+s[s.index("    print('PASS'"):]
p.write_text(s)
