"""Check loader-time overlays which the static linker cannot see."""
import json,re,sys
from pathlib import Path
if not __debug__:raise SystemExit('Enable assertions')
root=Path(sys.argv[1])
def audit(name):
    folder=root/name
    components=json.loads((folder/'new.json').read_text())['components']
    ref=json.loads(Path('../drivers',name+'-build','full-map.json').read_text())['components']
    for key in ('monitor-window','monitor-gates','cpx-monitor','qdispatch','cpx-control','cpx-gate'):
        assert components[key]==ref[key],(name,key)
    raw=(folder/'complete.img').read_bytes()
    # LD DE,dst / LD BC,n / LDIR / LD HL,src / second copy
    moves=list(re.finditer(rb'\x11\xe8\x13\x01(..)\xed\xb0\x21..\x11(..)\x01(..)\xed\xb0',raw,re.S))
    assert len(moves)==int(name.endswith('-63')),name
    for pair in moves:
        count,addr,size=[int.from_bytes(v,'little') for v in pair.groups()]
        assert (count,addr,size)==((20,0x12f4,12) if name.startswith('cpmsim') else (24,0x12d8,35))
        for lo,n in ((0x13e8,count),(addr,size)):
            print(name,'MMS writes',hex(lo),hex(lo+n-1))
            keys=('waiter','budget','control','preflight','transport','gateway','fifo','menu','legacy','replay')
            if 'rawread' in components:
                keys+=('rawread','rawkey','question','full')
            if 'queued' in components or 'queuekey' in components:
                keys+=('queued','queuekey')
            for key in keys:
                part=components[key]
                start=part['address']
                assert start+part['size']<=lo or start>=lo+n,(name,key,hex(start))
    print(name,'layout verified')
for name in ('cpmsim-63','romwbw-63','cpmsim-62','romwbw-62'):audit(name)
