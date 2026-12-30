"""Check receipts against corresponding builds before publishing the study."""
from pathlib import Path
import hashlib,json,re
if not __debug__:raise SystemExit("Assertions required")
for p in ('cpmsim','romwbw'):
    for profile,size,free in [('62',63488,''),('mms',64512,'122,240' if p=='cpmsim' else '244,992')]:
        code=f'{p}-{profile}'
        b=Path('runs')/f'{p}-{size//1024}'
        base=json.loads((Path('../drivers')/(b.name+'-build')/'full-map.json').read_text())['components']
        components=json.loads((b/'new.json').read_text())['components']
        assert components['driver-register']['size']==275
        assert components['verify']['size']==228
        assert sum(components[k]['size']-base.get(k,{}).get('size',0) for k in ('gateway','bios','character-devices','policy','printer','aliases'))==456
        digest=hashlib.sha256((b/'complete.img').read_bytes()).hexdigest()
        for replay in (False,True):
            s=Path(('saved-' if replay else 'tc-')+code+'.log').read_text()
            assert s.startswith('image '+digest) and s.endswith('COMPLETE\n')
            assert s.count('62 KiB COM passed' if not free else 'PASS 64512 through FCFFh') >= (1 if replay else 3)
            if free:
                values=re.findall(r'Free +[^(]+\(([^)]+) bytes\)',s)
                assert values == [free]*(1 if replay else 3),values
            if replay:assert 'A0:ATTACH' in s and 'REPLAY COMPLETE' in s
            else:assert "RUN 'rsx load tcap'\n'RSX rejected" in s
            assert '/Users/' not in s
            print(code,replay,s.count("RUN "))
            Path(('saved-' if replay else '')+code+'.txt').write_text(s)
