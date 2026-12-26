from pathlib import Path
import sys,subprocess,shutil
base=Path(sys.argv[1])
n=int(sys.argv[2])
sdk=Path('source/sdk/banked/shell')
tools=Path('source/tools/shell13')
shutil.copy(sdk/'shell.inc','.')
def asm(name,text):
    Path(name+'.mac').write_text(text)
    subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],check=True)
asm('service',Path('source/src/banked/shell/service.mac').read_text())
subprocess.run(['python3','source/sdk/banked/leaf.py','pack','SHELL','SHLL','service.com','shell.rsx','--large','--fixup','1'],check=True)
for name in ['probe','escape']:
    asm('lost' if name=='probe' else name,(tools/(name+'.mac')).read_text())
for name,op in [('shclear',134),('wake',133)]:
    asm(name,f'OPCODE EQU {op}\n'+(sdk/'control.mac').read_text())
s=(tools/'nest.mac').read_text().replace('CP 3','CP '+str(n))
if n==4:s=s.replace('LD B,26','LD B,17')
s=s.replace("DB 3,'BIG'","DB 125,'runmax;fprobe;ping;ECHO '\n        DS 101,65")
s=s.replace('        CALL SHEXIT','''        LD DE,2
        LD C,238
        CALL 5
        LD A,L
        AND 15
        ADD A,48
        LD E,A
        LD C,2
        CALL 5
        CALL SHEXIT''')
asm('nest',s)
asm('noack',s.replace('        CALL SHOPEN','''        CALL SHLOOK
        XOR A
        CALL SHGET
        CP 5
        JP Z,0
        CALL SHOPEN''').replace("4,'NEST'","9,'ECHO ONCE'"))
asm('partial',s.replace('        LD A,(SHDEPTH)','''        LD A,145
        CALL SHDO
        JP C,FAIL
        JP 0
        LD A,(SHDEPTH)''',1))
asm('pause',s.replace('        CP '+str(n),'        JP SHPAUSE',1))
s=(base/'probe.mac').read_text().replace('        LD DE,ONE',"""        LD DE,ROOT
        CP 'J'
        JP Z,SEND
        LD DE,ONE""").replace('ONE:    DB',"ROOT:   DB 4,'NEST'\nONE:    DB")
Path('probe.mac').write_text(s)
t=(base/'test.py').read_text()
t=t.replace("for key,lines in [","""for item in 'shell.rsx lost.com escape.com wake.com shclear.com nest.com noack.com partial.com pause.com'.split():
    cpm(str(P/item),'0:'+item)
for key,lines in [('spent',['PING','JNEST']),""")
t=t.replace(",('empty.com',b'')","").replace('else 3)','else 6)').replace('PROMPT,200','PROMPT,150 if rc else 8')
i=t.index("    test('ping'")
j=t.index("    test('ver /v'",i)
t=t[:i]+"""    test('rsx load shell','RSX updated')
    test('lost','Limits and stale token passed','Shell cancelled')
    test('partial','Shell cancelled')
    test('noack','Push 1','ONCE','Shell cancelled')
    test('lost;ping','Limits and stale token passed','Shell cancelled','43RESOLVER>ping',count=1)
    t.type_command('escape')
    t.expect('Ctrl-C now ',90)
    os.write(t.master,b'\\x03')
    t.expect('Shell cancelled',90)
    t.expect(PROMPT,90)
    test('rsx unload shll','RSX updated')
    test('rsx load shell','RSX updated')
    test('pause','Push 1')
    test('rsx unload shll','RSX rejected')
    test('wake','Pop 1')
    pushes=['Push '+str(i) for i in range(1,DEPTH+1)]
    def pops(left):return ['Pop '+str(i)+str(left) for i in range(DEPTH,0,-1)]
    test('jnest','03RESOLVER>jnest',*pushes,'82RESOLVER>runmax',big,'F REPORT ','81RESOLVER>ping','A'*101,*pops(1),count=3)
    test('jnest;echo TYPED;echo SECOND',pushes[0],'> TYPED','> SECOND',*pushes[1:],'82RESOLVER>runmax',big,'F REPORT ','81RESOLVER>ping',*pops(1),count=3)
    test('jnest;shclear;submit spent','03RESOLVER>jnest',pushes[0],'D2RESOLVER>PING','D1RESOLVER>JNEST',*pushes,'90RESOLVER>runmax',big,'F REPORT ','ECP budget',*pops(0),count=4)
    test('rsx unload shll','RSX updated')
    test('ping','03RESOLVER>ping',count=1)
    test('runmax',big,count=1)
    assert t.data.count(b'Shell cancelled')==5 and b'Unexpected return' not in t.data
    assert b'NEST FAILED' not in t.data and t.data.count(b'PASS 64512')==4
""".replace('DEPTH',str(n))+t[j:]
Path('run.py').write_text(t.replace('len(packets)==2','len(packets)==5'))
