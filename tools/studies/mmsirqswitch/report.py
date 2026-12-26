from pathlib import Path as P
from hashlib import sha256
import os
assert __debug__
for v in ('cp','rc'):
 for kind in ('ig0','ig1','ig2','igb','igp'):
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
        if key=='op':ops.append({k:[] for k in 'op send got rx read take step end'.split()})
        ops[-1][key].append(list(map(int,args)))
    bad=v=='rc' and kind=='igb'
    assert len(ops)==27+2*bad and all(len(o['end'])==1 for o in ops)
    if v=='rc':
        steps=[r for o in ops for r in o['step']]
        active=[sp for t,a,sp,m,i,l,h,w in steps if i and a<16384 and l==64]
        assert min(active)>=0x20f9
        first=ops[0]
        print(kind,'first IM2 enabled sample',next(r[0] for r in first['step'] if r[3:5]==[2,1]),'first read',first['read'][0], 'min enabled validation SP',hex(min(active)))
        if bad:
            assert marks.count(237)==2
            for o in ops[:2]:
                assert len(o['send'])==1 and o['end'][0][1]==0
                for key in ('rx','read','got'):assert [c for c,t in o[key]]==[65]
                for pc,state in [(0x1456,[2,1]),(0x1476,[1,0])]:
                    assert any(r[1]==pc and r[3:5]==state for r in o['step'])
            ops=ops[2:]
        else:
            print('caller guards unchanged / changed',marks.count(248),marks.count(239))
            assert marks.count(248)==27 and 239 not in marks
            assert all(any(r[1:3]==[5,0xaffc] for r in o['step']) for o in ops)
        if kind=='ig0':assert first['read'][0]==[67,2003]
        else:
            starts=[r for r in steps if r[1]==0xf61b]
            ends=[r for r in steps if r[1]==0xf63a]
            assert starts and len(starts)==len(ends)
            for a,b in zip(starts,ends):
                assert a[2]==b[2] and a[5:]==b[5:] and a[6:]==[63,62]
                assert a[2] in (0xfc20,0xfc1e,0xfc1c) or 0x6f00<a[2]<=0x7000
            assert all(r[6:]==[55,62] and r[3:5]==[1,0] for r in steps if r[1]==0x206d)
            assert all(r[2]!=0xaffc for r in steps if r[4])
            assert len((d/'br.bin').read_bytes())==155
            print('paired system interrupts',len(starts),'all restored page 62')
            if kind=='ig1':
                assert first['read'][0]==[65,496]
                assert any(r[:3]==[396,0xfd3f,0xfc22] for r in first['step'])
    assert marks.count(245)==27+2*bad and marks.count(247)==0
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
    control=False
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
    if bad:
        assert all(not o["send"] for o in ops)
        continue
    if kind=='igp' and v=='rc':
        for o in ops:
            assert len(o['send'])==5
            for key in ('rx','read','got'):
                assert [c for c,t in o[key]]==list(range(65,70)),(key,o['op'],o[key])
            assert o['end'][0][1]==0
        print('27 staggered bursts, 135/135')
        continue
    assert sum(len(o['send']) for o in ops)==96
    for p in (640,7680,73720):
        group=sorted([o for o in ops if o['op'][0][2]==p],key=lambda o:o['op'])
        assert [o['op'][0][0] for o in group]==[183,185]
        delay=[]
        for o in group:
            stop,over,ticks=o['end'][0]
            sent=[x for x, in o['send']]
            got=[c for c,x in o['got']]
            assert len(sent)==16 and sent[-1]<stop and (sent[0]<640)==(v=='rc' and kind in ('ig0','ig1'))
            assert got==sorted(set(got)) and all(65<=c<=80 for c in got)
            assert len(got)==16-over and len(o['take'])==(16 if v=='cp' else 0)
            assert all(x<stop for x, in o['take'])
            if v=='rc':
                assert [c for c,x in o['rx']]==list(range(65,81))
                assert got==[c for c,x in o['read']]
                delay.extend(x-sent[c-65] for c,x in o['read'])
            else:
                delay.extend(x-s for (x,),s in zip(o['take'],sent))
            assert over==({'ig0':2}.get(kind,0) if v=='rc' and p==640 else 0)
        print(' gap',p,'FILL COPY',*[len(o['got']) for o in group],'overruns',sum(o['end'][0][1] for o in group),'peak T',max(delay))
print('10 boots passed routing checks. Inspect overruns separately.')
