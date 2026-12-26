"""Compare fresh image maps and guest transcripts. Run with assertions on."""
import binascii,hashlib,json,sys,re
from pathlib import Path
base=Path(sys.argv[1])
def check(depth,platform):
    root=Path(str(depth))
    target=platform+'-63-build'
    disk=(root/target/'disk.img').read_bytes()
    manifest=json.loads((root/target/'full-map.json').read_text())
    prior=json.loads((base/target/'full-map.json').read_text())['components']
    components=manifest['components']
    assert manifest['common']==0xfd00
    for name in ['common','mms-fixed','mms-entry','leaf-engine','shell-reader','shell-overlay']:
        info=components[name]
        start=0x8000+info['offset']
        data=disk[start:start+info['size']]
        assert hashlib.sha256(data).hexdigest()==info['sha256'],name
        if name in ['common','mms-fixed','mms-entry']:
            assert info['sha256']==prior[name]['sha256']
        if name=='shell-overlay':
            assert len(data)==512 and binascii.crc_hqx(data,65535)==0
            assert len(data[:-2].rstrip(bytes(1)))==504
    assert components['leaf-engine']['size']==2048
    assert components['shell-reader']['size']==72
    cp=platform=='cpmsim'
    log=(root/('cp.log' if cp else 'rc.log')).read_text()
    assert log.rstrip().endswith('PASS') and log.count('Ledger ')==5
    assert 'Fixed bytes '+('512' if cp else '506') in log
    raw=(root/(platform+'63.txt')).read_bytes()
    data=raw[raw.index(b'BetterCP/M Banked 1.1'):]
    lines=[s.rstrip(b'\r').split(b'\r')[-1].rstrip() for s in data.split(b'\n')]
    t=b'\n'.join(s for s in lines if s).decode('ascii',errors='backslashreplace')
    assert t.count('Shell cancelled')==5 and t.count('> ONCE')==1
    assert t.count('RSX rejected')==1 and t.count('RSX updated')==4
    assert t.count('PASS 64512 through FCFFh')==4 and t.count('F REPORT ')==5
    assert 'Unexpected return' not in t and 'NEST FAILED' not in t
    assert 'Pop 14' in t.split('> wake\n')[1].split('> jnest\n')[0]
    for cmd in ['lost','partial','noack','lost;ping','escape']:
        block=t.split('> '+cmd+'\n')[1].split('Shell cancelled')[0]
        assert 'RSX updated' not in block and 'RESOLVER>' not in block
    offsets=[t.index('> '+s+'\n') for s in ['jnest','jnest;echo TYPED;echo SECOND','jnest;shclear;submit spent']]
    offsets.append(t.index('> rsx unload shll',offsets[-1]))
    for i in range(3):
        block=t[offsets[i]:offsets[i+1]]
        assert re.findall('Push (\\d)',block)==(['1'] if i==2 else [])+list('1234'[:depth])
        assert re.findall('Pop (\\d\\d)',block)==[str(d)+str(int(i!=2)) for d in range(depth,0,-1)]
        assert block.index('Push '+str(depth))<block.index('PASS 64512')<block.index('F REPORT')<block.index('Pop ')
        assert ('A'*101 in block)==(i!=2)
        if i==2:
            assert '90RESOLVER>runmax' in block and 'ECP budget' in block and 'RESOLVER>ping' not in block
        else:
            assert '82RESOLVER>runmax' in block and '81RESOLVER>ping' in block
    print(platform,depth,'levels',hashlib.sha256(disk[:131072]).hexdigest())
    print(t)
for platform in sys.argv[2:] or ['cpmsim','romwbw']:
    for depth in (3,4):check(depth,platform)
