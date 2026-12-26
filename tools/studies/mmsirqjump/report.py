from pathlib import Path as P
from hashlib import sha256
import os
assert __debug__
for v in ('cp','rc'):
 for kind in ('jb0','jb2','jb3'):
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
    early=v=='rc' and kind.endswith('3')
    assert marks.count(245)==27 and marks.count(247)==0
    assert marks.count(246)==0
    lst=(d/(tag.name+'.resident.lst')).read_text().splitlines()
    def addr(label):return int(next(l for l in lst if l.endswith(label+':') or ' '+label+':' in l)[:4],16)
    assert addr('ARMED')+8<=1024 and addr('DATA0')==1024
    assert addr('TEMPLATE')+(106 if v=='cp' else 98)<=(0x15b8 if v=='cp' else 0x1600)
    assert 'IM 2' not in (d/'wide.mac').read_text()
    assert addr('IRQLIMIT')<=0x1ee0
    if v=='rc':
        sw=(d/'switch.bin').read_bytes()
        assert len(sw)==768 and sw[0x78:0x7a]==bytes.fromhex('c3fd')
        assert sw[0xc3]==245 and sw[0xfd]==217
        if kind!='jb0':
            for n in range(2,25):
                slot=3*(n+1)
                assert sw[slot]==195
                target=int.from_bytes(sw[slot+1:slot+3],'little')-0xfd00
                assert sw[target:target+3]==bytes([62,min(17,n),24])
                assert target+4+int.from_bytes(sw[target+3:target+4],'little',signed=True)==0x116
            assert sw[0x116:0x11b]==bytes.fromhex('d947c386fd')
            assert sw[0x101:0x112]==bytes(17)
            assert sw[0xc3:0xd9]==bytes.fromhex('f5e52101fedb81777dfe1128043c32c6fde1f1fbed4d')
        print('switch',sha256(sw).hexdigest())
    control=v=='rc' and kind=='jb0'
    assert marks.count(242)==marks.count(244)==1 and 243 not in marks and 249 not in marks
    k=marks.index(242)
    pattern=[240 if control else 241,232 if control else 233]*23
    if v=='rc':pattern.extend([241,232])
    assert marks[k-len(pattern)*10:k]==pattern*10
    assert marks[k+1:k+14]==[235 if control else 234]*12+[244]
    print('BIOS 2-24 guards preserved',0 if control else 230,'of 230, incoming A unchanged',230 if control else 0)
    print('real SECTRAN guards preserved',0 if control else 12,'of 12, translated table and eight unsupported returns passed')
    print(v,kind,'bytes after parent record',addr('IRQLIMIT')-0x1e07)
    print('snapshot checks',marks.count(245),'mismatches',marks.count(246),'I differences',marks.count(247))
    print(v,kind,'T',sum(o['end'][0][0] for o in ops),'sha256',sha256(raw).hexdigest())
    assert sum(len(o['send']) for o in ops)==96
    for p in (640,7680,73720):
        group=sorted([o for o in ops if o['op'][0][2]==p],key=lambda o:o['op'])
        assert [o['op'][0][0] for o in group]==[183,185]
        delay=[]
        for o in group:
            stop,over,ticks=o['end'][0]
            sent=[x for x, in o['send']]
            got=[c for c,x in o['got']]
            assert len(sent)==16 and sent[-1]<stop and (sent[0]<640)==early
            assert got==sorted(set(got)) and all(65<=c<=80 for c in got)
            assert len(got)==16-over and len(o['take'])==(16 if v=='cp' else 0)
            assert all(x<stop for x, in o['take'])
            if v=='rc':
                assert [c for c,x in o['rx']]==list(range(65,81))
                assert got==[c for c,x in o['read']]
                delay.extend(x-sent[c-65] for c,x in o['read'])
            else:
                delay.extend(x-s for (x,),s in zip(o['take'],sent))
            if not early or p!=640:assert over==0
        print(' gap',p,'FILL COPY',*[len(o['got']) for o in group],'overruns',sum(o['end'][0][1] for o in group),'peak T',max(delay))
print('6 boots passed routing checks including the expected Option C guard changes. Inspect overruns separately.')
