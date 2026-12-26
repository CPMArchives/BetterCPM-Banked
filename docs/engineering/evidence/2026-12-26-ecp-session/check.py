"""Compare guest results, including controls which demonstrate lost context."""
from pathlib import Path
import os,sys,json,hashlib,re,runpy

def clean(path):
    raw=path.read_bytes()
    data=raw[raw.index(b'BetterCP/M Banked 1.1'):]
    lines=[s.rstrip(b'\r').split(b'\r')[-1].rstrip() for s in data.split(b'\n')]
    return b'\n'.join(s for s in lines if s).decode('ascii',errors='backslashreplace')

def image_check(platform):
    folder=Path(platform+'-63-build')
    report=json.loads((folder/'full-map.json').read_text())
    assert report['common']==0xfd00
    original=(folder/'disk.img').read_bytes()
    scratch=Path('checked.img')
    scratch.write_bytes(original)
    runpy.run_path('install.py')['install'](scratch)
    check=scratch.read_bytes()
    scratch.unlink()
    # The runtime RC warm stub overwrites the cold-only tail. Keep the
    # entire shared slot free from experimental additions on both targets.
    for start,end in [(0x12d8,0x1300),(0x13e8,0x1400),(0x1718,0x17f4),(0x1c00,0x1e00)]:
        assert check[0x7f80+start:0x7f80+end]==original[0x7f80+start:0x7f80+end]
    assert original[61824:61824+8704]==check[61824:61824+8704]
    for key in ['common','mms-fixed','mms-entry']:
        segment=report['components'][key]
        i=0x8000+segment['offset']
        data=check[i:i+segment['size']]
        assert data==original[i:i+len(data)]
        assert hashlib.sha256(data).hexdigest()==segment['sha256']
    print('Core with shell overlay',hashlib.sha256(check[:131072]).hexdigest())

def profile(platform,depth,bound):
    label='final' if bound else 'control'
    print(platform,depth,'levels',label)
    old=Path.cwd()
    os.chdir(label+str(depth))
    try:
        image_check(platform)
        log=Path(platform+'.log').read_text()
        assert log.rstrip().endswith('PASS') and log.count('Ledger ')==7
        assert ('Fixed bytes '+('512' if platform=='cpmsim' else '506')) in log
        assert Path('shell/ONE.RSX').stat().st_size==512
        assert Path('shell/one.bin').stat().st_size==(409 if depth==3 else 436)
        assert Path('shell/one.mac').read_text().count('        CP '+str(depth)+'\n        JR NC,BAD')==1
        manager=Path('shell/manager.bin').read_bytes()
        if depth==4:
            assert manager.count(bytes.fromhex('2e9be9'))==1
            manager=manager.replace(bytes.fromhex('2e9be9'),bytes.fromhex('2e80e9'))
        assert hashlib.sha256(manager).hexdigest()=='0c6a83d0f07eaff0c83851ec6f922f830e40a967ccb30f5aa3c5ba9774eafcf5'
        print('Carrier',hashlib.sha256(Path('shell/ONE.RSX').read_bytes()).hexdigest())
        text=clean(Path(platform+'63.txt'))
        names=['MENU','FILES','VIEW','TOOLS'][:depth]
        assert text.count('PASS 64512 through FCFFh')==6
        assert text.count('F REPORT ')==7
        assert text.count('COPY REFUSED')==text.count('STALE REFUSED CALLBACK OK')==5
        assert text.count('EMPTY PASS')==3
        assert text.count('RSX rejected')==6
        assert text.count('RSX updated')==6
        for cmd in ['FIRST','NEXT','LAST','PART','NOACK','GAPOUT']:
            block=text.split(cmd+' CHECKED')[1]
            assert block.split('RSX rejected')[0].strip().endswith('rsx unload xone')
            assert block.split('RSX rejected')[0].count('>')==1
        for cmd in ['DROP','FREE','HEAL','CUT','REPAIR','AGAIN']:
            assert text.count(cmd+' CHECKED')==1
        assert text.count('FRAME READY')==text.count('PARKED CLOSED')==text.count('ORDINARY COPY PASS')==1
        assert text.count(names[-1]+' SAVED '+str(depth)+' LINE 125')==5
        assert text.count('VERIFIED 36 POP')==5*depth
        assert 'PROBE FAILED' not in text and '> AFTER' not in text
        offsets=[text.index('> '+x+'\n') for x in ['jnest','submit nest','submit spent','jnest;echo TYPED;echo SECOND','jnest;cancel;submit spent']]
        offsets.append(text.index('> empty',offsets[-1]))
        for i,credit in enumerate([1,0,0,1,0 if bound else 1]):
            block=text[offsets[i]:offsets[i+1]]
            assert block.count('F REPORT ')==block.count('PASS 64512 through FCFFh')==1
            assert block.index('LINE 125')<block.index('PASS 64512')<block.index('F REPORT ')<block.index('VERIFIED 36 POP')
            denied=i==2 or (bound and i==4)
            if i==4:
                assert block.count('MENU SAVED')==2 and block.count('FILES SAVED')==1
                assert block.index('PARKED CLOSED')<block.index('D2RESOLVER>PING')<block.index('D1RESOLVER>JNEST')
            if denied:
                assert '90RESOLVER>runmax' in block and 'ECP budget' in block
                assert 'RESOLVER>ping' not in block and 'Ab7x' not in block
            else:
                assert ('91' if i==1 else '82')+'RESOLVER>runmax' in block
                assert ('90' if i==1 else '81')+'RESOLVER>ping' in block
                assert 'Ab7x'*25+'Z' in block
            assert [str(credit)+name+' VERIFIED 36 POP '+str(j) for j,name in reversed(list(enumerate(names)))]==re.findall(r'\d[A-Z]+ VERIFIED 36 POP \d',block)
        print(text if bound else text[offsets[-2]:offsets[-1]])
    finally:
        os.chdir(old)
for p in sys.argv[1:] or ['cpmsim','romwbw']:
    for n in (3,4):
        for bound in (False,True):
            profile(p,n,bound)
for p in sys.argv[1:] or ['cpmsim','romwbw']:
    for depth in (3,4):
        root=Path('final'+str(depth))
        log=(root/(p+'.highlog')).read_text()
        assert log.rstrip().endswith('PASS') and log.count('Ledger ')==2
        text=clean(root/(p+'63.high'))
        assert 'FILES SAVED' not in text and 'PROBE FAILED' not in text
        assert text.count('F REPORT ')==2 and text.count('PASS 64512 through FCFFh')==1
        assert text.index('SESSION 257 READY')<text.index('83RESOLVER>ping')<text.index('CLOSED 257')<text.index('03RESOLVER>ping')
        print(p,depth,'levels, sequence high byte')
        print(text[text.index('> jnest;turn'):text.index('> stat mem',text.index('> jnest;turn'))])
