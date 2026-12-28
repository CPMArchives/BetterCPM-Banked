"""Verify retained boot receipts. Pass 0 for just the four shared-link runs."""
from pathlib import Path
import sys
assert __debug__
for platform in ('cpmsim','romwbw'):
    for profile in ('62','mms'):
        aux=platform=='cpmsim' and sys.argv[1:]!=['0']
        for mode in (('aux','trial') if aux else ('trial',)):
            name=f'{platform}-{profile}-{mode}.txt'
            data=Path(name).read_text()
            assert 'Traceback' not in data
            assert data.count('sent on independent port 5')==(2 if mode=='aux' else 0)
            for marker in ('RETRY serviced with 8 outstanding, 192 host-held, zero credit',
                           'SKIP serviced without an application read',
                           'ORDER OK 200 bytes, 200 credit returns, quoted control sequences intact',
                           'copy.txt=multi.txt','lst:=letter.txt','Z*','PTY BREAK'):
                assert marker in data,(name,marker)
            assert data.endswith('BOOT COMPLETE\nPIP AND COPY VERIFIED\n')
            if profile=='mms':
                resident=512 if platform=='cpmsim' else 506
                assert f'resident {resident} slot 512' in data
                assert data.count('MMS 1.0 active')==2 and data.count('PASS 64512 through FCFFh')==2
            else:
                assert 'resident ' not in data and data.count('62 KiB COM passed')==2
            print(name,'verified')
