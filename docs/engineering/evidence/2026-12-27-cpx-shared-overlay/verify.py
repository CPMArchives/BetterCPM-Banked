"""Replay the ordered console evidence and cross-check media against the placement inputs."""
import csv, hashlib, re, sys, binascii
from pathlib import Path
root=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
rows=list(csv.DictReader((root.parent/'evidence/results.csv').open()))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('case TPA MMS_fixed package_bytes after_RCP commands input_sha256 shell_sha256 overlay_sha256 terminal_sha256'.split())
cases=sorted((root/'runs').iterdir())
assert len(cases)==24
for d in cases:
    n=d.name
    log=(root/(n+'.log')).read_text()
    assert log.endswith('COMPLETE\n'),n
    plat,profile,policy,*extra=n.split('-')
    held='held' in extra
    origin=f'{plat}-{profile}-A'+('-held' if held else '')+'-final'
    digest=next(r['input_sha256'] for r in rows if r['case']==origin)
    assert log.startswith('initial '+digest+'\n')
    img=(d/'boot.img').read_bytes()
    off=img.index(b'BCP1')-9
    shell=img[off:off+8704]
    assert binascii.crc_hqx(shell,65535)==0 and sha(shell) in log
    assert sha((d/'rcp.cpx').read_bytes())=='bcf372b3dccea5e88df938c6e842b6abf9df62cbf7224d65ff8014e543ce26fb'
    pages=100 if profile=='62' else (52 if plat=='romwbw' else 84)
    fixed=(506 if plat=='romwbw' else 512) if profile=='mms' else 0
    s=(d/'terminal.bin').read_bytes().replace(b'\r',b'')
    if plat=='romwbw':
        assert b'HBIOS application banks: 3' in s
        if not fixed:assert 'RUN assign' not in log
    if fixed:
        assert f'resident {fixed} slot 512' in log
        assert b'Pinned 8704' in s
    big=b'62 KiB COM passed' if profile=='62' else b'PASS 64512 through FCFFh'
    def free(k):return f'{k:02X}h free pages'.encode()
    rcp=b'BetterCP/M 1.3'
    file=b'BEG-'+b'1234567890'*13+b'-END'
    events=[b'CHAIN READY',free(pages),free(pages-33)]
    if 'stress' in extra:
        events += [free(0),b'PEAK active',b'CPX refused',b'RCP     PEAK    00h free pages',big,b'[new]PEAK active',b'MEDIA CHANGED',b'CPX unavailable',rcp,b'?',b'MEDIA CHANGED',b'PEAK active',b'CPX removed',b'?',big,rcp,file,b'RCP     '+free(pages-33)]
    else:
        basic=[rcp,b'RELAY    TXT',file,b'BRAV active',b'TELL active']
        events += [b'RCP     BRAV    TELL    '+free(pages-45),*basic]
        if policy=='cache':events += [b'[hit]TELL active',big,b'[new]TELL active',b'[hit]TELL active']
        events += [b'BetterCP/M Banked 1.3']*2+[b'CPX refused']*4
        events += [free(0),b'FULL active',b'CPX refused',b'RCP     BRAV    TELL    FULL    00h free pages',big,b'FILE WILL NOT FIT',b'NDR']
        if fixed:
            events += [b'Sweep passed',b'Free bytes %08Xh'%(244992 if plat=='romwbw' else 122240)]
        events += [b'FULL active',*basic,b'CPX removed',b'RCP     TELL    FULL    04h free pages',b'?',b'TELL active',b'FULL active',file,free(0),b'BRAV active',b'CPX removed',b'CPX removed',b'BetterCP/M Banked 1.3',b'TELL active',free(pages),free(pages-8),b'CPX refused']
        events += [b'PK'+bytes([v,v])+b' active' for v in range(65,73)]
        events += [b'CPX removed',b'MORE active',b'PKAA    PKBB    PKCC    PKEE    PKFF    PKGG    PKHH    MORE    '+free(pages-8)]
    pos=0
    for ev in events:
        assert ev in s[pos:],(n,ev)
        pos=s.index(ev,pos)+len(ev)
    assert b'A0 [ROOT]>' in s[pos:]
    w.writerow([n,63488 if profile=='62' else 64512,fixed,pages*256,(pages-33)*256,log.count('RUN '),digest,sha(shell),sha((d/'cpxstudy.sys').read_bytes()),sha((d/'terminal.bin').read_bytes())])
