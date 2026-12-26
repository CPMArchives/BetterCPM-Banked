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

def profile(platform,depth):
    key=platform+'63'
    print(platform,depth,'levels')
    control=clean(Path(str(depth))/(key+'.boundary'))
    fragment=control.split('> jnest;echo TYPED\n')[1].split('> empty')[0]
    assert '83RESOLVER>runmax' in fragment and '2MENU VERIFIED 36 POP 0' in fragment
    assert '81RESOLVER>runmax' in control and 'D2RESOLVER>JNEST' in control
    print('Before correction')
    for line in control.splitlines():
        if any(s in line for s in ['RESOLVER>', 'VERIFIED 36 POP 0','> TYPED','ECP budget']):
            print(line)
    old=Path.cwd()
    os.chdir('final'+str(depth))
    try:
        image_check(platform)
        log=Path(platform+'.log').read_text()
        assert log.rstrip().endswith('PASS') and log.count('Ledger ')==6
        assert ('Fixed bytes '+('512' if platform=='cpmsim' else '506')) in log
        assert Path('shell/ONE.RSX').stat().st_size==512
        assert Path('shell/one.mac').read_text().count('        CP '+str(depth)+'\n        JR NC,BAD')==1
        text=clean(Path(key+'.txt'))
        names=['MENU','FILES','VIEW','TOOLS'][:depth]
        assert text.count('PASS 64512 through FCFFh')==5
        assert text.count('F REPORT ')==6
        assert text.count('COPY REFUSED')==4
        assert text.count('EMPTY PASS')==1
        assert 'RSX updated' in text.split('> rsx unload xone')[1]
        assert 'PROBE FAILED' not in control
        assert text.count(names[-1]+' SAVED '+str(depth)+' LINE 125')==4
        assert text.count('VERIFIED 36 POP')==4*depth
        assert 'PROBE FAILED' not in text and '> AFTER' not in text
        offsets=[text.index('> '+x+'\n') for x in ['jnest','submit nest','submit spent','jnest;echo TYPED;echo SECOND','empty']]
        for i,credit in enumerate([1,0,0,1]):
            block=text[offsets[i]:offsets[i+1]]
            assert block.count('F REPORT ')==block.count('PASS 64512 through FCFFh')==1
            assert block.index('LINE 125')<block.index('PASS 64512')<block.index('F REPORT ')<block.index('VERIFIED 36 POP')
            assert ('Ab7x' in block)==(i!=2)
            if i==2:
                assert 'ECP budget' in block and 'RESOLVER>ping' not in block
            assert [str(credit)+name+' VERIFIED 36 POP '+str(j) for j,name in reversed(list(enumerate(names)))]==re.findall(r'\d[A-Z]+ VERIFIED 36 POP \d',block)
        print('After correction')
        print(text)
    finally:
        os.chdir(old)
for p in sys.argv[1:] or ['cpmsim','romwbw']:
    for n in (3,4):
        profile(p,n)
