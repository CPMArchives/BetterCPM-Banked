from pathlib import Path as P
from hashlib import sha256
import os
assert __debug__
for v in ('cp','rc'):
 for mode,loud,quiet in [('masked','cb0','cq0'),('period','cp1x','cq1'),('bridge','ci0','cq2')]:
  for kind in [quiet,loud]:
    d=P(f'integrate-{kind}{v}-{v}-single-fit')/v
    b=(P(os.environ['SAFE'])/kind/v).read_text()
    tag=d/f'boot-study-{v}63'
    data=tag.with_suffix('.log').read_bytes()
    assert 'PASS ABI' in b and data.count(b'PASS 64512 through FCFFh')==2
    assert all(x in data for x in [b'MMS WIDE PASS',b'MMS SHARE PASS',b'PRES OK',b'RECLAIM OK',b'INFO TEST PASS'])
    assert '\nsize '+('512' if v=='cp' else '492')+'\n' in b
    assert 'shared helper '+('247' if v=='cp' else '255')+' max 8372608' in b
    marks=[int(x.split()[0]) for x in tag.with_suffix('.trace').read_text().splitlines()]
    calls=[marks[j-1]-210 for j,x in enumerate(marks) if x==250]
    assert all(calls.count(n)>=4 for n in range(15))
    assert marks[-19:]==[205]*5+[206,205]+[205,206]*6
    raw=(d/'events').read_bytes()
    ops=[]
    for line in raw.decode().splitlines():
        key,*args=line.split()
        if key=='op':ops.append({k:[] for k in 'op send got rx read take end'.split()})
        ops[-1][key].append(list(map(int,args)))
    assert len(ops)==27 and all(len(o['end'])==1 for o in ops)
    t=sum(o['end'][0][0] for o in ops)
    if mode=='masked' and kind==quiet:ref=t
    print(v,mode,kind,t,'T',('%.3f%%'%(100*(t/ref-1)) if kind==quiet else ''),sha256(raw).hexdigest())
    assert sum(len(o['send']) for o in ops)==(0 if kind==quiet else 96)
    if kind==quiet:continue
    for p in [640,7680,73720]:
        group=[o for o in ops if o['op'][0][2]==p]
        assert sorted(o['op'][0][0] for o in group)==[183,185]
        delay=[]
        for o in group:
            stop,over,ticks=o['end'][0]
            sent=[x for x, in o['send']]
            got=[c for c,x in o['got']]
            assert len(sent)==16 and sent[-1]<stop and got==sorted(set(got))
            assert all(65<=c<=80 for c in got)
            if v=='rc':
                assert [c for c,x in o['rx']]==list(range(65,81))
                assert got==[c for c,x in o['read']] and len(got)+over==16
                delay.extend(x-sent[c-65] for c,x in o['read'])
            elif mode!='masked':
                assert len(o['take'])==16
                delay.extend(x-s for (x,),s in zip(o['take'],sent))
            if v=='cp' or mode=='bridge':assert len(got)==16
            assert all(x<stop for x, in o['take'])
        print(' gap',p,'received FILL/COPY',*[len(o['got']) for o in sorted(group,key=lambda a:a['op'])],
              'overrun',sum(o['end'][0][1] for o in group),'peak T',max(delay,default='deferred'))
print('PASS 12 boots')
