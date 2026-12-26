from pathlib import Path
import hashlib,json,re,sys
base=Path(sys.argv[1])
def transcript(root,platform,ops=False):
    logname={'cpmsim':('cp','ops'),'romwbw':('rc','rcops')}[platform][ops]
    log=(root/(logname+'.log')).read_text()
    assert log.rstrip().endswith('PASS') and log.count('Ledger ')==(2 if ops or root.name.startswith('control') else 5)
    assert 'Fixed bytes '+('512' if platform=='cpmsim' else '506') in log
    raw=(root/(platform+'63'+('.ops' if ops else '.txt'))).read_bytes()
    lines=[v.rstrip(b'\r').split(b'\r')[-1].rstrip() for v in raw[raw.index(b'BetterCP/M Banked'):].split(b'\n')]
    return b'\n'.join(v for v in lines if v).decode('ascii',errors='backslashreplace')

def verify(depth,platform):
    root=Path(str(depth))
    folder=platform+'-63-build'
    build=root/folder
    disk=(build/'disk.img').read_bytes()
    m=json.loads((build/'full-map.json').read_text())
    original=json.loads((base/folder/'full-map.json').read_text())['components']
    assert m['common']==0xfd00
    c=m['components']
    assert c['watch']['size']==104 and c['files']['size']<=0x240
    for name in ['watch','files','bdos','common','mms-entry','mms-fixed']:
        entry=c[name]
        start=entry['offset']+0x8000
        assert hashlib.sha256(disk[start:start+entry['size']]).hexdigest()==entry['sha256']
        if name=='bdos':
            # Two addresses of adapter routines move with the added CALL.
            old=(base/folder/'disk.img').read_bytes()[start:start+entry['size']]
            new=disk[start:start+entry['size']]
            assert [j for j in range(len(old)) if old[j]!=new[j]]==[0x584,0x8ba]
            for j in (0x584,0x8ba):
                assert new[j]==old[j]+3 and new[j+1]==0x48
        elif name not in ('watch','files'):
            assert entry['sha256']==original[name]['sha256']
    print(platform,depth,'levels',hashlib.sha256(disk[:131072]).hexdigest())
    if platform=='cpmsim':
        control=Path('control'+str(depth))
        prior=transcript(control,platform)
        assert re.findall(r'(..)RESOLVER>PING',prior)==['D2','D2','E1','D2']
        print(prior[prior.index('> submit same'):prior.index('> rsx unload')])
        old=transcript(control,platform,True)
        assert re.findall(r'(..)RESOLVER>PING',old)==['D2']*7
        print('Prior image')
        print(old[old.index('> submit w21'):old.index('> rsx unload')])
    ops=transcript(root,platform,True)
    assert re.findall(r'(..)RESOLVER>PING',ops)==['E1']*4+['D2']*3
    assert ops.count('OP PASS ')==7
    print('Individual operations')
    print(ops[ops.index('> submit w21'):ops.index('> rsx unload')])
    t=transcript(root,platform)
    assert t.count('PASS 64512 through FCFFh')==4 and t.count('F REPORT ')==5
    assert t.count('Observer depth')==1 and '> AFTER' not in t
    assert all(x not in t for x in ['ECHO DROP','ECHO SKIP','ECHO OLD','NEST FAILED','TEST FAIL','SH IO'])
    for case in ['same','eq','aware','deq']:
        block=t.split('> submit '+case+'\n')[1].split('> submit ')[0].split('> jnest')[0]
        assert re.findall(r'(..)RESOLVER>PING',block)==['E1']
    assert re.findall(r'Pop (\d\d)',t)==[str(i)+str(a) for a in (1,1,0) for i in range(depth,0,-1)]
    assert t.count('ECP budget')==1
    print(t)
for p in sys.argv[2:] or ['cpmsim','romwbw']:
    for n in (3,4):verify(n,p)
