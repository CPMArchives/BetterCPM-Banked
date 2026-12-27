"""Validate all eight receipts before copying them to the study."""
from pathlib import Path
import hashlib, json, re

if not __debug__:
    raise SystemExit('Assertions required')
receipts = {}
for plat in ('cpmsim', 'romwbw'):
    for profile in ('62', 'mms'):
        high = profile == 'mms'
        size = 63 if high else 62
        root = Path('runs/protected') / f'{plat}-{size}'
        base = json.loads((Path('../drivers')/(root.name+'-build')/'full-map.json').read_text())
        new = json.loads((root/'new.json').read_text())
        rows = new['components']
        assert base['rsx'] == new['rsx'] and new['rsx']['resident'] == 2044
        for key in ('system', 'bridge', 'common', 'mms-fixed'):
            assert rows.get(key) == base['components'].get(key)
        assert ('mms-fixed' in rows) == high
        assert new['common'] == 256 + 1024*size
        assert rows['guard']['size'] == 121 and rows['guard']['core_size'] == 79
        assert rows['policy']['size'] == 152 and rows['driver-register']['size'] == 275
        assert rows['aliases']['size'] == 154
        assert sum(rows[key]['size'] for key in ('guard','policy','aliases')) - 140 - 143 == 144
        digest = hashlib.sha256((root/'complete.img').read_bytes()).hexdigest()
        for case, checks, refused, allowed in [('main',3,14,6),('isolated',2,6,6),('graph',2,4,4)]:
            name = f'{plat}-{profile}-{case}'
            s = Path('safe-'+name+'.log').read_text()
            assert s.startswith('image '+digest+' ') and s.endswith('COMPLETE\n'), name
            assert '/Users/' not in s and 'Traceback' not in s
            assert s.count('PASS 64512 through FCFFh' if high else '62 KiB COM passed') == checks
            if high:
                resident, free = (512,'122,240') if plat == 'cpmsim' else (506,'244,992')
                assert f'resident {resident} slot 512' in s
                assert re.findall(r'Free +[^(]+\(([^)]+) bytes\)',s) == [free]*checks
            results = re.findall(r"RUN 'rsx unload \w+'\n'RSX (\w+)", s)
            assert results.count('rejected') == refused and results.count('updated') == allowed
            assert len(results) == refused+allowed
            assert "RUN 'rsx load tcap'\n'RSX rejected" in s
            if case == 'isolated':
                assert "RUN 'clock'\n'Route 3" in s
            elif case == 'graph':
                assert "RUN 'rsx load user'\n'RSX rejected" in s
                assert "RUN 'rsx load user'\n'RSX updated" in s
                assert "RUN 'auto'\n'Route 3" in s
            else:
                after = s.split("RUN 'armed'",1)[1].split("RUN 'idledev'",1)[0]
                assert re.findall("RUN '([^']+)'",after) == ['rsx unload tick','submitio','finishio','rsx unload tick']
                assert after.count('RSX rejected') == 2 and after.count('Accepted') == 2
            print(name,refused,allowed,checks)
            receipts[name] = s
for name,s in receipts.items():
    Path(name+'.txt').write_text(s)
