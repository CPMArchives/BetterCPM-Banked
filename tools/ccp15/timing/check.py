"""Check the paired dispatch windows and account for every stimulus."""
import ast
from pathlib import Path
import sys

def parse(path):
    rows=[]
    for line in path.read_text().splitlines():
        command, data=line.split(' [',1)
        raw,reply=data.split('] ',1)
        events=ast.literal_eval('['+raw+']')
        d,g=([int(x) for x in next(s for s in events if s.startswith(k)).split()[1:]] for k in ['D ','G '])
        assert g[0]>=d[5] and g[0]>=g[1]>=g[2]
        rows.append((command,reply,d[0],g[0]))
    return rows

def verify(folder):
    a,b=[parse(folder/(n+'.gap')) for n in ('control','c3')]
    assert len(a)==len(b)==17
    for base,test in zip(a,b):
        assert base[:2]==test[:2] and test[3]<=base[3],(base,test)
        print(base[0],base[2:],test[2:])
    for name in ('control','c3'):
        cases=(folder/(name+'.load')).read_text().split('RECOVERED\n')
        assert cases.pop()=='' and len(cases)==12
        for i,case in enumerate(cases):
            lines=case.splitlines()
            mode,period,phase=map(int,lines[0].split()[1:])
            assert (mode,period)==[(0,61440),(0,7680),(1,73720),(1,14744)][i//3]
            assert phase==[0,12000,36000][i%3]
            req=[s.split() for s in lines if s.startswith('REQ ')]
            assert [int(s[1]) for s in req]==list(range(16))
            assert all(0<=int(s[2])-phase-j*period<32 for j,s in enumerate(req))
            done,lost,left,peak=map(int,next(s for s in lines if s.startswith('END ')).split()[1:])
            ack=[s.split() for s in lines if s.startswith('ACK ' if mode else 'READ ')]
            assert done==len(ack) and done+lost==16 and not left
            assert peak==max(int(s[-1]) for s in ack)
            if not mode:
                received=''.join(s[1] for s in ack)
                assert lines[-1]=='EDITOR '+received
                print(name,period,phase,done,lost,peak,received)
            else:
                print(name,period,phase,done,lost,peak)
if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    verify(Path(sys.argv[1]))
