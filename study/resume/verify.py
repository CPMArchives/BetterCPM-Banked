"""Check the positive and negative receipts kept with this study."""
from pathlib import Path
import re
assert __debug__
for platform in ('cpmsim','romwbw'):
    for profile in ('mms','62'):
        stem=f'{platform}-{profile}'
        trial,edge=[Path(f'{stem}-{case}.txt').read_text() for case in ('trial','boundary')]
        assert trial.splitlines()[0]==edge.splitlines()[0]
        assert 'Traceback' not in trial+edge
        if profile=='mms':
            n=512 if platform=='cpmsim' else 506
            assert all(f'resident {n} slot 512' in text for text in (trial,edge))
            assert trial.count('MMS 1.0 active')>=2
        else:
            assert 'resident ' not in trial+edge
        big='PASS 64512 through FCFFh' if profile=='mms' else '62 KiB COM passed'
        assert trial.count(big)==2 and big in edge
        assert trial.count('ARMEDZ CONTINUED')==2
        assert r'ARMED\x07FZ CONTINUED' in trial
        assert 'HOST WINDOW text, attributes and cursor restored' in trial
        assert re.search(r"^PIP 'lst:=multi.txt.*\*copy.txt=multi.txt.*\*lst:=letter.txt.*Z\*'",trial,re.M)
        assert trial.endswith('BOOT COMPLETE\nPIP AND COPY VERIFIED\n')
        assert '7 forwarded, 64 withheld and then delivered in order' in edge
        assert edge.endswith('8 forwarded, Skip blocked for 6s with guest running\n')
        print(stem,'resume verified, full queue obstruction reproduced')
