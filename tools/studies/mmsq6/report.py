from pathlib import Path
assert __debug__
rows=[]
raw=[]
def trace(p,tag,ext):
    return [r.split() for r in (p/(tag+'.'+ext)).read_text().splitlines()]
for profile in ('exx','dma','fault','rc'):
    p=Path(profile)
    rc=profile=='rc'
    tag='boot-study-'+('rc63' if rc else 'cp63')
    lines=(p/'study.txt').read_text().splitlines()
    assert lines[-1]=='PASS '+tag
    fixed=int(lines[2].split()[1])+(7 if rc else 0)
    bank,overlay=map(int,lines[3].split()[1:4:2])
    assert fixed<=512 and bank<=2048 and overlay+(0 if rc else 22)<=128
    log=(p/(tag+'.log')).read_bytes()
    assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
    for phrase in [b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Image offline']:
        assert log.count(phrase)>=2
    assert b'TPA 64512 bytes' in log
    ts=trace(p,tag,'trace')
    seq=[204,201,202,201]+([234,235] if profile=='fault' else [])+[202,201,230,231,232,233,202]
    assert [int(r[0]) for r in ts]==seq*2
    assert all(r[2:4]==['0','0'] for r in ts if r[0] in ['201','232','233'])
    raw.extend([profile,lines[0],lines[3]])
    if profile!='fault':
        alias=tag.replace('study','alias')
        a=(p/(alias+'.log')).read_bytes()
        assert a.count(b'MMS PASS')==2 and a.count(b'MMS FAIL')==1
        assert (p/'alias.txt').read_text().splitlines()[-1]=='ALIAS DETECTED'
    if profile in ('dma','fault'):
        ds=trace(p,tag,'dma')
        assert [int(r[0]) for r in ds]==seq*2
        assert all(int(r[4])==(r[0]=='235') for r in ds)
        for r in ds:
            if r[0] in ('235','231','233'):
                assert int(r[1])=={'235':1,'231':32,'233':0}[r[0]]
                raw.append(f'device marker {r[0]} copies {r[1]} rejected {r[4]}')
    raw.extend(' '.join(r) for r in ts)
    def elapsed(id):
        (t,)={int(r[1])-18 for r in ts if int(r[0])==id}
        return t
    rows.append((profile,fixed,bank,overlay,elapsed(231),elapsed(233)))
for name in ['verify','pagesprobe']:
    def listing(profile):
        lines=Path(profile,'boot-study-cp63.'+name+'.lst').read_text().splitlines()
        return [r for r in lines if not r.startswith('Z80/8080-')]
    assert listing('exx')==listing('dma')
print('# Q6 isolated measurements\n')
print('| Build | Fixed bytes | Storage bytes | Overlay bytes | READ + scan T | Raw scan T |')
print('|---|---:|---:|---:|---:|---:|')
for row in rows:print('| '+' | '.join(map(str,row))+' |')
print('\nBoth cycles agreed on each scan. All primary profiles detected the alias. The fault runs rejected the second of three writes and verified the prefix and unchanged suffix.\n')
print('Raw gateway intervals include 18 marker T-states. Markers 230–231 bracket READ and scan. Markers 232–233 bracket the raw map, scan, neighbor check and restore. Markers 234–235 bracket the faulting WRITE.\n\n~~~')
print(*raw,sep='\n')
print('~~~')
