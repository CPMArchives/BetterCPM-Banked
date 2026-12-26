"""SHELL_LAB contains live/, d/, r62/, r63/, checkcpmsim/ and checkromwbw/."""
from pathlib import Path
import os,sys,re,hashlib,binascii,tempfile
root=Path(os.environ['SHELL_LAB']).resolve()
sys.path.insert(0,str(root/'repo/tools'))
from banked_mms import module
out=Path.cwd()
def log(w,profile,runner):
    machine,k=profile.split('-')[-2:]
    assert (w/runner).read_text().strip().endswith(f'PASS {machine} {k}')
    rows=[r.rstrip().split(b'\r')[-1].strip() for r in (w/profile/'console.log').read_bytes().split(b'\n')]
    text='\n'.join(''.join(chr(c) if 32<=c<127 else f'\\x{c:02x}' for c in r) for r in rows if r)
    assert 'PROBE FAILED' not in text and str(root) not in text
    (out/(profile+'.txt')).write_text(text+'\n')
    return text
for machine in ['cpmsim','romwbw']:
    rc=machine=='romwbw'
    for k in (62,63):
        w=root/(f'r{k}' if rc else 'd')
        profile=f'{machine}-{k}'
        text=log(w,profile,f'{machine}{k}.log')
        markers=['FIRST CHECKED','RSX rejected','NEXT CHECKED','RSX rejected','DROP CHECKED',
                 'LAST CHECKED','RSX rejected','FREE CHECKED','MENU SAVED','RSX rejected','FILES SAVED',
                 'COPY REFUSED','STALE REFUSED CALLBACK 3','VIEW SAVED 3 LINE 125',
                 'VIEW VERIFIED 36 POP 2','FILES VERIFIED 36 POP 1','MENU VERIFIED 36 POP 0',
                 'AGAIN CHECKED','ORDINARY COPY PASS']
        pos=0
        for marker in markers:pos=text.index(marker,pos)+len(marker)
        for marker in set(markers):assert text.count(marker)==markers.count(marker)
        assert text.count('PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed')==2
        assert text.count('TPA available: '+str(k)+'K')==2
        print(profile,'PASS')
        if k==62:
            if rc:assert 'MMS unavailable' in text
            continue
        assert text.count('Free bytes %08Xh'%(244992 if rc else 122240))==2
        disk=(w/profile/'boot.img').read_bytes()
        assert binascii.crc_hqx(disk[0x9b80:0x9c80],65535)==0
        with tempfile.TemporaryDirectory() as temp:
            fixed=module(Path(temp),'mms' if rc else 'fixed',0x5600,rc=rc)[0]
        assert len(fixed)==(506 if rc else 512)
        assert disk[0xd580:0xd780]==fixed.ljust(512,b'Z')
        print(machine,len(fixed),'fixed bytes matched')
        bad=log(root/('check'+machine),'negative-'+profile,'missing.log')
        assert bad.count('missing or invalid')==1 and 'PASS 64512' in bad and 'MMS active' not in bad
        print(machine,'missing command PASS')
hashes=[]
for s in (root/'d/hashes').read_text().splitlines():
    if re.match('^[0-9a-f]{64} ',s):
        name=s[65:]
        for directory in ('d','r62','r63'):
            assert hashlib.sha256((root/directory/name).read_bytes()).hexdigest()==s[:64]
        hashes.append(s[:64]+'  '+name)
assert len(hashes)>20
(out/'SHA256SUMS').write_text('\n'.join(sorted(hashes))+'\n')
