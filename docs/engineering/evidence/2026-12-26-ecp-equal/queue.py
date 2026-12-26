from pathlib import Path
import sys,hashlib,shutil
dri=Path(sys.argv[1])
assert hashlib.sha256(dri.read_bytes()).hexdigest()=='58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c'
shutil.copyfile(dri,'dri.com')
s=Path('run.py').read_text().replace("for key,lines in [","""cpm(str(P/'dri.com'),'0:dri.com')
cpm('0:dri.com','readback')
assert (w/'readback').read_bytes()==(P/'dri.com').read_bytes()
for key,lines in [('eq',['LEGACY R3','PING']),('deq',['DRI R3','ECHO DRIOLD']),('nest2',['LEGACY EQ','ECHO SKIP','ECHO SKIP']),('aware',['SUBMIT R3','ECHO DROP']),""")
i=s.index("    test('lost'")
j=s.index('    pushes=',i)
s=s[:i]+"""    test('submit same','E1RESOLVER>PING',count=1)
    test('submit eq','E1RESOLVER>PING',count=1)
    test('submit aware','E1RESOLVER>PING',count=1)
    test('submit nest2;echo AFTER','Observer depth')
    test('submit two;ping','D2RESOLVER>PING','D1RESOLVER>PING','DONE','43RESOLVER>ping',count=3)
    test('submit mix','E1RESOLVER>PING','E0RESOLVER>PING','DONE',count=2)
    test('legacy rev','E1RESOLVER>PING','E0RESOLVER>PING','DONE',count=2)
    test('dri two','D2RESOLVER>PING','D1RESOLVER>PING','DONE',count=2)
    test('submit deq','E1RESOLVER>PING',count=1)
    assert b'ECHO SKIP' not in t.data and b'ECHO DROP' not in t.data
"""+s[j:]
s=s.replace("    assert t.data.count(b'Shell cancelled')==5 and b'Unexpected return' not in t.data","    assert b'Shell cancelled' not in t.data")
Path('testqueue.py').write_text(s)
