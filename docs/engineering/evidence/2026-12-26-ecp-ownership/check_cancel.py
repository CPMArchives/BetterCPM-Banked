"""Compare before and after images separately from the acquisition trial."""
from pathlib import Path

for root in [Path('explicit'), Path('auto')]:
    for platform in ['cpmsim','romwbw']:
        if root.name == 'explicit':
            assert (root/(platform+'fix.com')).stat().st_size == 3999
        for phase in ['cancel','repair']:
            data=(root/(platform+'63.'+phase)).read_bytes()
            lines=[s.rstrip(b'\r').split(b'\r')[-1].rstrip() for s in
                   data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n')]
            console=b'\n'.join(s for s in lines if s)
            assert b'PASTLIMIT' not in console and b'LEGACYEND' not in console
            assert b'> SIBLING' not in console and b'echo SIBLING' in console
            assert b'echo AFTER' in console
            assert (b'> AFTER' in console) == (phase == 'cancel')
            assert console.count(b'03RESOLVER>ping') == 2
            if phase == 'repair':
                assert b'43RESOLVER>ping' in console
                assert b'PASS 64512 through FCFFh' in console
            print(root,platform,phase,'observed pending AFTER' if phase=='cancel' else 'both refusals cancelled pending text')
            print(console[console.index(b'CONTROL OK'):].decode('ascii',errors='backslashreplace'))
