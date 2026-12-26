from pathlib import Path as P
import os,sys,hashlib,re
assert __debug__
home=P(os.environ['SAFE'])
def folder(tag,v):
    return P(f'integrate-{tag}-{v}-single-fit')/v
def check(name,width,room,v,profile):
    tag=name+v+profile
    root=folder(tag,v)
    base=root/('boot-study-'+v+'63')
    build=(home/name/(v+profile)).read_text()
    assert 'PASS ABI' in build
    assert 'shared helper '+str(247 if v=='cp' else 255)+' max 8372608' in build
    assert ('\nsize '+('512' if v=='cp' else '492')+'\n') in build
    data=base.with_suffix('.log').read_bytes()
    assert data.count(b'PASS 64512 through FCFFh')==2
    assert all(x in data for x in (b'MMS WIDE PASS',b'INFO TEST PASS',b'MMS SHARE PASS',b'RECLAIM OK',b'PRES OK'))
    trace=[int(s.split()[0]) for s in base.with_suffix('.trace').read_text().splitlines()]
    assert trace[-19:]==[205]*5+[206,205]+[205,206]*6
    ids=[trace[i-1]-210 for i,n in enumerate(trace) if n==250]
    assert all(ids.count(j)>=4 for j in range(15))
    rc=v=='rc'
    top=0x20ff if rc else 0x20f7
    lst=base.with_suffix('.resident.lst').read_text()
    assert ('31 ff 20' if rc else '31 f7 20') in lst
    assert 'BACKUP: DS '+str(48+room)+',0' in lst
    ops={};ends=[];keys=set();changed=[];used=[0,0]
    events=(root/'events').read_bytes()
    for line in events.decode().splitlines():
        k,num,*args=line.split()
        assert k in ('op','end','irq','changed'),line
        i=int(num)
        if k=='op':ops[i]=int(args[0])
        if k=='end':
            assert args==['0']
            ends.append(i)
        if k=='changed':changed.append(i)
        if k!='irq': continue
        pc,sp,low=map(lambda x:int(x,16),args)
        assert sp-low==width
        idx=int(sp>=0xfd50)
        limit=(top,0xfd80)[idx]
        assert 0<=limit-sp<=(room,48)[idx]
        used[idx]=max(used[idx],limit-low)
        key=(ops[i],pc,sp)
        assert key not in keys
        keys.add(key)
    assert list(ops)==ends==list(range(1,28))
    assert changed==([1,6] if width+2>room else [])
    if profile=='irq':
        assert used==[2+width,24+width],used
        for op in [183,185]:
            for pc,sp in [(0x1410 if rc else 0x3d5,top-2),(0x2086 if rc else 0x207e,top),(0x2089 if rc else 0x2081,0xfd80),(0x52e if rc else 0x52a,0xfd80)]:
                assert (op,pc,sp) in keys
    else: assert not keys
    print(tag,room,width,len(keys),*used,changed or '-',hashlib.sha256(events).hexdigest())
print('build validation_bytes frame_bytes acks validation_used common_used changed_ops events_sha256')
for v in ('cp','rc'):
    check('ia4',4,16,v,'off')
    for room,widths in ((16,[4,14,16]),(22,[16,20,22])):
        for width in widths:check(('ia' if room==16 else 'ib')+str(width),width,room,v,'irq')
    for name,expect in [('SPGRID',b'MMS SWEEP OK'),('MAPGRID',b'PRES OK')]:
        f=folder('irplace'+name+v,v)/('boot-study-'+v+'63.log')
        assert expect in f.read_bytes()
        print(v,name,expect.decode())
