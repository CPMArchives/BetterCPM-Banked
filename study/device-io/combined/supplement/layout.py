"""Compare assembled boot bytes and live Bank 0 ranges before emulator tests."""
import hashlib
import json
import sys
from pathlib import Path

if not __debug__: raise SystemExit('Enable assertions')
root=Path(sys.argv[1])
controls=Path(sys.argv[2]) if len(sys.argv)>2 else root
for mode in ('base','tc','direct'):
    targets=sorted((root/(mode+'-out')).glob('*/new.json'))
    assert len(targets)==(4 if mode=='base' else 2)
    for path in targets:
        label=path.parent.name
        meta=json.loads(path.read_text())
        a=meta['components']
        image=(path.parent/'complete.img').read_bytes()
        assert ('ecp-reply' in a)==(mode!='direct')
        assert meta['common']==int(label[-2:])*1024+256
        live=[]
        for name,r in a.items():
            # Separate load records, relocated overlays and boot media have
            # different lifetimes. Compare direct Bank 0 components only.
            if r.get('address')!=r['offset']+128:continue
            lo=r['address']
            hi=lo+r['size']
            live.append((lo,hi,name))
            assert hashlib.sha256(image[0x7f80+lo:0x7f80+hi]).hexdigest()==r['sha256'],name
            for start,end in [(0x1718,0x1798),(0x7c00,0x7e00)]:
                assert hi<=start or lo>=end,(label,name)
        live.sort()
        for left,right in zip(live,live[1:]):
            assert left[1]<=right[0],(label,left,right)
        ends={name:hi for lo,hi,name in live}
        assert ends['bios']<=0x7c4
        assert ends['recovery-warm']<=0x1077 and ends['fifo']<=0x1080
        assert ends['budget']<=0x1000
        assert a['gateway']['address']==0x17c0 and a['control']['address']==0x1898
        if mode!='direct':
            assert ends['assoc-decode']==0x17c0
            assert ends['ecp-reply']<=0x4bf0
            ref=json.loads((controls/(mode+'-controls')/(label+'-build')/'full-map.json').read_text())
            for key in ['memory','rsx','common']:assert meta[key]==ref[key],key
            for key in ['mms-fixed','common','cpx-overlay','monitor-window','bridge']:
                assert a.get(key)==ref['components'].get(key),key
        # The verifier is staged at 3500h and executes at 6100h in Bank 2.
        assert a['verify']['address']==0x3500
        assert image[0xb530:0xb537]==bytes.fromhex('2a4229115443b7')
        assert image[0xb568:0xb56e]==bytes.fromhex('c3ee61c3bf62')
        for call in ('cdb061c0','cde861','cdeb61'):
            assert image[0x8000:0xed80].count(bytes.fromhex(call))==1
        pos=image.index(bytes.fromhex('cdb061c0'),0x8000)
        match=a['driver-register']['symbols']['MATCH']
        assert image[pos+7:pos+10+(mode=='base')]==(b'\0' if mode=='base' else b'')+b'\xcd'+match.to_bytes(2,'little')
        print(mode,label,len(live),'direct ranges, BIOS ends %04X, MATCH %04X, RSX %d'%(ends['bios']-1,match,meta['rsx']['resident']),hashlib.sha256(image).hexdigest())
