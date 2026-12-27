"""Check control maps and emulator transcripts, then report paired timings."""
import hashlib,json,re,statistics
from pathlib import Path

if not __debug__:
    raise SystemExit('Assertions required')
receipts={}
for plat in ('cpmsim','romwbw'):
    for profile in ('mms','62'):
        hi=profile=='mms'
        case=f'{plat}-{profile}'
        root=Path('runs/protected')/f"{plat}-{63 if hi else 62}"
        data=json.loads((root/'new.json').read_text())
        rows=data['components']
        base=json.loads((Path('../drivers')/(root.name+'-build')/'full-map.json').read_text())
        assert data['common']==base['common']==256+1024*(63 if hi else 62)
        assert data['rsx']==base['rsx']
        for key in ('common','bridge','mms-fixed','system'):
            assert rows.get(key)==base['components'].get(key)
        assert ('mms-fixed' in rows)==hi
        sizes={'waiter':128,'control':91,'budget':22,'policy':157,'printer':127,
               'guard':121,'driver-register':275,'character-devices':116}
        for key,value in sizes.items():
            assert rows[key]['size']==value,(key,rows[key])
        assert rows['bios']['size']-base['components']['bios']['size']==21
        s=Path('binary-'+case+'.log').read_text()
        digest=hashlib.sha256((root/'complete.img').read_bytes()).hexdigest()
        assert s.startswith('image '+digest) and s.endswith('COMPLETE\n'),case
        assert s.count('PASS 64512 through FCFFh' if hi else '62 KiB COM passed')==2
        if hi:
            resident,free=(512,'122,240') if plat=='cpmsim' else (506,'244,992')
            assert f'resident {resident} slot 512' in s
            assert re.findall(r'Free +[^(]+\(([^)]+) bytes\)',s)==[free]*2
        assert '/Users/' not in s and 'FAIL' not in s
        for cmd in 'ready offline normal checkio binary busy retry gone late finish unknown async'.split():
            line=s.split("RUN '"+cmd+"'\n",1)[1].splitlines()[0]
            assert ' PASS' in line
        assert "RUN 'rsx unload both'\n'RSX rejected" in s and "RUN 'rsx unload both'\n'RSX updated" in s
        times=[(int(n),float(ms)) for n,ms in re.findall(r'TIMING (\d+) 128 ([.0-9]+)',s)]
        assert [n for n,_ in times]==[1,8]*3
        pairs=[(times[i][1],times[i+1][1]) for i in (0,2,4)]
        print(case,statistics.median(a for a,b in pairs),statistics.median(b for a,b in pairs),
              round(1000*statistics.median(b-a for a,b in pairs)/(128*7),2))
        receipts[case]=s
for case,s in receipts.items():
    Path(case+'.txt').write_text(s)
