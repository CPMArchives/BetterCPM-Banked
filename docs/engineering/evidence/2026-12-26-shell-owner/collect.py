"""Run from the new evidence directory with B and C work directories as arguments."""
import sys,re
from pathlib import Path
assert len(sys.argv)==3
for mode,root in zip('BC',sys.argv[1:]):
    base=Path(root)
    assert (base/'one.bin').stat().st_size==(263 if mode=='C' else 282)
    assert (base/'hook.bin').stat().st_size==205
    hashes=sorted(s[:64]+'  '+s[65:] for s in (base/'hashes').read_text().splitlines() if re.match(r'^[a-f0-9]{64} ',s))
    assert len(hashes)>=20
    Path(mode+'-SHA256SUMS').write_text('\n'.join(hashes)+'\n')
    for machine in ('cpmsim','romwbw'):
        for size in (62,63):
            profile=f'{machine}-{size}'
            log='c.log' if profile=='cpmsim-63' else f'{machine}{size}.log'
            assert (base/log).read_text().strip().endswith(f'PASS {machine} {size}')
            data=(base/profile/'console.log').read_bytes()
            rows=[r.rstrip().split(b'\r')[-1].strip() for r in data.split(b'\n')]
            text='\n'.join(''.join(chr(c) if 32<=c<127 else f'\\x{c:02x}' for c in r) for r in rows if r)
            assert '/Users/' not in text and 'PROBE FAILED' not in text
            busy='RSX rejected'
            ok='RSX updated'
            markers=[f'TPA available: {size}K']
            for event in ('BEGIN','GAPIN','GAPOUT'):
                markers.extend([ok,event+' OK',busy,'CLEAN OK','CLEAN OK'])
                if mode=='B' and event!='BEGIN':markers.extend([busy,'FREE OK'])
                markers.append(ok)
            markers.extend([ok,'EXTRA OK','BEGIN OK','CLEAN OK','CLEAN OK',busy,'FREE OK',ok,
                ok,'NOACK OK','UNCLAIMED','CLEAN OK','CLEAN OK','EMPTY PASS',
                'PART OK','CLEAN OK','CLEAN OK','EMPTY PASS','MENU SAVED',busy,
                'FILES SAVED','COPY REFUSED','VIEW SAVED','VIEW VERIFIED 36 POP 2',
                'FILES VERIFIED 36 POP 1','MENU VERIFIED 36 POP 0',ok,ok,
                'ORDINARY COPY PASS',ok,f'TPA available: {size}K'])
            pos=0
            for m in markers:pos=text.index(m,pos)+len(m)
            for m in set(markers):assert text.count(m)==markers.count(m),(m,text.count(m),markers.count(m))
            assert text.count('PASS 64512 through FCFFh' if size==63 else '62 KiB COM passed')==2
            Path(f'{mode}-{profile}.txt').write_text(text+'\n')
            print(mode,profile,'PASS')
