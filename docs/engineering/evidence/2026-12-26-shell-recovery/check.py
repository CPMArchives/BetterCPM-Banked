"""Verify the order of fault and recovery markers in normalized console logs."""
from pathlib import Path
for platform in ('cpmsim','romwbw'):
    for k in (62,63):
        path=Path(__file__).with_name(f'{platform}-{k}.txt')
        log=path.read_text()
        edge='PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed'
        ver=f'TPA available: {k}K'
        markers=[ver,'RSX updated','MISS OK','?','EMPTY PASS','RSX rejected','RECOVER OK','RSX updated']
        for case in ('MISS','REFUSE','STAGE','HALFLINE'):
            markers.extend(['RSX updated','EXTRA OK',case+' OK'])
            if case=='MISS': markers.append('?')
            if case=='REFUSE': markers.append('NO CLAIM')
            markers.extend(['PROBE FAILED EMPTY','NO CLAIM'] if case=='HALFLINE' else ['EMPTY PASS'])
            markers.extend(['RSX rejected','RECOVER OK','EMPTY PASS','RSX rejected','FREE OK','RSX updated'])
        markers.extend(['RSX updated','MENU SAVED','FILES SAVED','VIEW SAVED',edge,
                        'VIEW VERIFIED 36 POP 2','FILES VERIFIED 36 POP 1',
                        'MENU VERIFIED 36 POP 0','RSX updated',edge,ver])
        pos=0
        for marker in markers:
            pos=log.index(marker,pos)+len(marker)
        for marker in set(markers)-{'?'}:
            assert log.count(marker)==markers.count(marker),(path,marker)
        assert log.count('PROBE FAILED')==1
        print(path.name,'PASS')
