"""PYTHONPATH=tools python3 -B tools/studies/ccpbank/maps.py KIT NEW_OUTPUT ROM"""
import sys,json,os
from pathlib import Path
import build_banked_13 as build
stage=build.stage
kit,out,rom=(Path(p).resolve() for p in sys.argv[1:])
def capture(target):
    tree=stage(target)
    p=tree/'tools/build_banked.py'
    s=p.read_text()
    mark='        return dict(**profile, storage='
    assert s.count(mark)==1
    p.write_text(s.replace(mark,'''        import os
        Path(os.environ['CCP_MAPS'],sha256(self.disk).hexdigest()+'.json').write_text(
            json.dumps(dict(split=split,common=COMMON,components=self.map,symbols=symbols)))
'''+mark))
    return tree
build.stage=capture
os.environ['CCP_MAPS']=str(out)
if not out.exists():
    build.build(kit,out,rom)
from hashlib import sha256
with (out/'62.dsk').open('rb') as stream:
    stream.seek(32768+0x9e00)
    linear=sha256(stream.read(2048)).hexdigest()
summary={}
for f in sorted(out.glob('*.json')):
    r=json.loads(f.read_text())
    c=r['components']
    mode=('c' if c['cpx-overlay']['sha256']==linear else 'r')+('l' if r['common']==0xf900 else 'm' if 'mms-fixed' in c else 'p')
    # Exclude cold staging, XSUB, command and I/O workspaces and recovery reservations.
    ranges=[(0x6df4,0x6e00),(0x12d8,0x1300),(0x13e8,0x1400),(0x117e,0x117f),
            (0x1e00,0x4000),(0xe00,0x1000),(0x1718,0x1900),(0x496d,0x4991),(0x4b00,0x4b80)]
    for v in c.values():
        a=v['offset']+128
        if 256<=a<0x6e00 and not 0x1e00<=a<0x4000:
            ranges.append((a,a+v['size']))
    pos=256
    gaps={}
    for a,b in sorted(ranges+[(0x6e00,0x6e00)]):
        if a>pos:gaps['%04X'%pos]=a-pos
        pos=max(pos,b)
    summary[mode]=dict(core_sha256=f.stem,split=r['split'],common=r['common'],
        ccp=r['symbols']['ccp'],gap_total=sum(gaps.values()),largest=max(gaps.values()),
        gaps=gaps,linked={k:[v['offset']+128,v['size']] for k,v in c.items() if k in
        ('cpx-control','cpx-gate','cpx-monitor','mms-fixed','batchinput','common','launch')})
assert len(summary)==6
print(json.dumps(summary,indent=2,sort_keys=True))
