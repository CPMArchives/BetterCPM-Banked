from pathlib import Path as P
from hashlib import sha256
import os
assert __debug__
for v in ('cp','rc'):
 for kind in ('natfac','natfull','natkey'):
    d=P(f'integrate-{kind}{v}-{v}-single-fit')/v
    b=(P(os.environ['SAFE'])/kind/v).read_text()
    raw=(d/'native').read_bytes()
    lines=raw.decode().splitlines()
    def rows(prefix):return [x.split() for x in lines if x.startswith(prefix+' ')]
    tag=d/f'boot-study-{v}63'
    data=tag.with_suffix('.log').read_bytes()
    print(kind,v,'trace',sha256(raw).hexdigest())
    print(next(s for s in b.splitlines() if s.startswith('boot-study-')))
    assert b'BetterCP/M Banked 1.1' in data
    assert not rows('timeout') and not rows('nested')
    irqs=rows('interrupt')
    if v=='cp':
        assert not irqs and not rows('timer_write')
        assert {x[1] for x in rows('io')}=={'0','1'} and all(x[-1]=='0' for x in rows('io'))
        print('status and data ports used, timer writes 0, accepted interrupts 0')
    else:
        ret=rows('return')
        assert len(irqs)==len(ret)>0
        for x,y in zip(irqs,ret):
            assert x[1:3]==y[1:3] and x[7:]==['63','im','1','vector','cd60ff40','proxy','ff60','e3ed73','acia','1']
            assert int(x[2],16)-int(y[4],16)==4 and 0xff00-int(y[6],16)==14
        print('ACIA matched returns',len(ret),'system-page-50 entries',sum(x[4]=='50' for x in irqs),'interrupted 4 private 14')
        if kind=='natfac':
            k=next(i for i,x in enumerate(lines) if x.startswith('interrupt ') and 'pages 50 ' in x)
            print('\n'.join(lines[k:k+6]+lines[k+82:k+89]))
    if kind=='natfac':
        assert 'FACTORY PASS' in b
        continue
    assert 'PASS ABI' in b and data.count(b'PASS 64512 through FCFFh')==2
    assert all(x in data for x in [b'MMS WIDE PASS',b'MMS SHARE PASS',b'PRES OK',b'RECLAIM OK',b'INFO TEST PASS'])
    assert '\nsize '+('512' if v=='cp' else '492')+'\n' in b
    assert 'shared helper '+('247' if v=='cp' else '255')+' max 8372608' in b
    marks=[int(x.split()[0]) for x in tag.with_suffix('.trace').read_text().splitlines()]
    calls=[marks[j-1]-210 for j,x in enumerate(marks) if x==250]
    assert all(calls.count(n)>=4 for n in range(15))
    assert marks[-19:]==[205]*5+[206,205]+[205,206]*6
    bulk=rows('bulk')
    assert len(bulk)==27 and all(x[3]=='0' for x in bulk)
    assert len({x[-1] for x in bulk})==1
    visits=rows('mms')
    assert len(visits)==23 and all(x==visits[0] for x in visits)
    print('27 bulk intervals, 0 open samples, 23 stack loans, 15 selectors, BIG twice, PRES passed')
    print(*visits[0])
    if kind=='natkey':
        send=(d/'send.txt').read_text().strip()
        assert send.endswith(': 0 0') and 'CP 051H' in (d/'wide.mac').read_text()
        print(send,'Q read via BDOS 1')
        if v=='rc':
            i=max(i for i,x in enumerate(lines) if x.startswith('bulk '))
            print('\n'.join(lines[i:i+3]))
