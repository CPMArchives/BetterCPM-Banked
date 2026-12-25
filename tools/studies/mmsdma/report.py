from pathlib import Path
assert __debug__
raw=[]
summary=[]
inputs=set()
print('# cpmsim synchronous transfer results\n')
print('| Loop | Bank 0 | Overlay | Storage span | Spare storage | Read T-states | Write T-states |')
print('|---|---:|---:|---:|---:|---:|---:|')
for v in ['exx','record','direct']:
    p=Path(v)
    lines=(p/'study.txt').read_text().splitlines()
    inputs.add(lines[0])
    assert lines[-1]=='PASS boot-study-cp63'
    assert lines[1:3]==['units 65536','size 480']
    bank,overlay=map(int,lines[3].split()[1:4:2])
    assert bank<=2048 and overlay+22<=128
    assert 'PCMP:' in (p/'boot-study-cp63.pagesprobe.lst').read_text()
    log=(p/'boot-study-cp63.log').read_bytes()
    assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
    for msg in [b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Z80HDB USB test disk',b'PROBE    COM',b'Image offline',b'Erase?']:
        assert log.count(msg)>=2,msg
    a=(p/'boot-alias-cp63.log').read_bytes()
    assert a.count(b'MMS PASS')==2 and a.count(b'MMS FAIL')==1
    assert (p/'alias.txt').read_text().splitlines()[-1]=='ALIAS DETECTED'
    trace=(p/'boot-study-cp63.trace').read_text()
    raw.extend([v,trace])
    rows=[r.split() for r in trace.splitlines()]
    assert [int(r[0]) for r in rows]==[204,201,202,201,202,201,202]*2
    for i in (1,3,5,7,8,10,12):assert rows[i][2:4]==['0','0']
    for i in (2,9):assert rows[i][4:]==['0800',format(2047+bank,'04x')]
    t=p/'timing'
    samples=set()
    calls={'exx':[0,0],'record':[32,64],'direct':[32,32]}[v]
    dma=(p/'boot-study-cp63.dma').read_text()
    raw.extend(['device',dma])
    assert [int(r.split()[4]) for r in dma.splitlines()]==[0,0,0,0,0,0,4 if v!='exx' else 0]*2
    def device(path,cost):
        records=[r for r in path.read_text().splitlines() if r.split()[0] in ('212','214')]
        assert [int(r.split()[1]) for r in records]==calls
        assert [int(r.split()[2]) for r in records]==[x*cost for x in calls]
        assert all(r.split()[4]=='0' for r in records)
        raw.extend(['device',*records])
        return [int(r.split()[5]) for r in records]
    wall=[]
    for i in range(1,4):
        run=(t/f'{i}.txt').read_text().splitlines()
        assert run[:3]==lines[:3] and run[3].split(" client")[0]==lines[3].split(" client")[0] and run[-1]=='PASS boot-study-cp63'
        markers=[r for r in (t/f'{i}.trace').read_text().splitlines() if r.split()[0] in ('212','214')]
        assert [r.split()[0] for r in markers]==['212','214']
        raw.extend([f'{v} run {i}',*markers])
        wall.append(device(t/f"{i}.dma",0))
        samples.add(tuple(int(r.split()[1])-18 for r in markers))
    (read,write),=samples
    print(f'| {v} | 480 | {overlay} | {bank} | {2048-bank} | {read} | {write} |')
    assert (t/'slow.txt').read_text().splitlines()[-1]=='PASS boot-study-cp63'
    device(t/'boot-study-cp63.dma',768)
    charged=[r for r in (t/'boot-study-cp63.trace').read_text().splitlines() if r.split()[0] in ('212','214')]
    raw.extend(['charged',*charged])
    totals=[int(r.split()[1])-18 for r in charged]
    assert totals==[read+calls[0]*768,write+calls[1]*768]
    summary.append((v,*totals,*[sorted(x)[1] for x in zip(*wall)]))
assert len(inputs)==1
print('\n| Loop | Charged read T | Charged write T | Median host read ns | Median host write ns |')
print('|---|---:|---:|---:|---:|')
for row in summary:print('| '+' | '.join(map(str,row))+' |')
print('\nAll three loops passed two full cycles including the physical pattern check. All detected the alias. All three timing pairs per loop agreed.\n')
print('Device rows show marker, copies, charged T, host copy ns, rejected commands and host interval ns. Ignore the first elapsed host interval. Raw intervals follow the gateway trace format. Timing markers 212 and 214 include 18 T-states of instrumentation.\n\n~~~')
print(*inputs,*raw,sep='\n')
print('~~~')
