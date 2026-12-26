"""Fail closed on guest, timing, serial, routing, memory or stack discrepancies."""
from pathlib import Path
import os, sys, hashlib
assert __debug__
for prefix in sys.argv[1:]:
    v=prefix[-2:]
    tag='boot-study-'+v+'63'
    d=Path(f'integrate-{prefix}-{v}-single-fit')/v
    log=(Path(os.environ['SAFE'])/prefix[:-2]/v).read_text()
    guest=(d/(tag+'.log')).read_bytes()
    print(prefix)
    assert 'PASS ABI '+tag in log and 'Traceback' not in log
    assert ('size 512\n' if v=='cp' else 'with pre-save and scratch 506\n') in log
    assert 'pinned 8576' in log
    for line in log.splitlines():
        if line.startswith(('boot-study-', 'size ', 'with pre-save','XSUB ', 'end before','irq banked','linked minimum','pinned ', 'bank ')):
            print(line)
    for name in ['resident.mac',tag+'.log','events','depth']:
        print(name,hashlib.sha256((d/name).read_bytes()).hexdigest())
    for k,n in [('QC PASS',6),('PHASE PASS',3),('PRES OK',1),('MMS WIDE PASS',1),
                ('MMS unavailable',4),('Free bytes 007FBE80h',2),('MMS PASS',3),
                ('PASS 64512 through FCFFh',4),('NO SLOT',1),('01 counter',1)]:
        count=guest.count(k.encode())
        assert count==n,(k,count,n)
        print(k,count)
    assert b'FAIL' not in guest and b'MASKED' not in guest
    rows=[line.split() for line in (d/'depth').read_text().splitlines()]
    assert '2113  ff' in (d/(tag+'.resident.lst')).read_text() if v=='cp' else '2104  ff' in (d/(tag+'.resident.lst')).read_text()
    for kind,limit in [(0,22),(1,48)]:
        hits=[int(r[1]) for r in rows if int(r[0])==kind]
        if not hits:
            assert kind==0 and v=='cp'
            print('validation masked on cpmsim')
        else:
            print('interruptible depth',max(hits),'+ 16 of',limit)
            assert max(hits)+16<=limit
    trace=[int(r.split()[0]) for r in (d/(tag+'.trace')).read_text().splitlines()]
    assert trace.count(206)==7 and trace.count(234)==12 and trace.count(245)==27
    assert not set(trace).intersection([235,239,246,247,249])
    if v=='rc':assert trace.count(248)==27
    print('7 fault injections, 12 BIOS stack probes, 27 loan comparisons')
    ops=[]
    for r in (d/'events').read_text().splitlines():
        k,*values=r.split()
        if k=='op':ops.append({})
        ops[-1].setdefault(k,[]).append(tuple(map(int,values)))
    assert len(ops)==28
    gaps=[]; delivered=0; ticks=0; delays=[]
    for op in ops:
        stop,over,tick=op['end'][0]
        ticks+=tick
        sent=[t for t, in op.get('send',[])]
        got=[a for a,t in op.get('got',[])]
        assert not over and got==list(range(65,65+len(sent)))
        assert len(sent) in [0,5,16] and all(t<stop for t in sent)
        delivered+=len(got)
        if v=='rc':
            assert [a for a,t in op.get('read',[])]==got
            taken=[t for a,t in op.get('read',[])]
            steps=op['step']
            mask=next(t for t,pc,*_ in steps if pc==0xfd66)
            enabled=next(t for t,pc,sp,im,iff,*_ in steps if t>mask and iff)
            gaps.append(enabled-mask)
        else:
            taken=[t for t, in op.get('take',[])]
        assert len(taken)==len(sent)
        delays.extend(b-a for a,b in zip(sent,taken))
    assert delivered in (96,140)
    print('ordered console bytes',delivered,'overruns 0, peak send-to-receiver T',max(delays),'timer stimuli',ticks)
    if gaps:
        assert set(gaps)=={205},set(gaps)
        print(len(gaps),'RomWBW handoffs, all 205 T to enabled fetch')
        routes=[r.split() for r in (d/'routes').read_text().splitlines()]
        n=0
        for i,r in enumerate(routes):
            if r[1]=='13ed':
                assert r[2:4]==['6ffe','4017'] and routes[i+1][1:3]==['57ec','fc20']
                n+=1
        assert n>1000
        print(n,'terminal MMS dispatches')
    print('PASS\n')
