"""Validate captured guest results. Run with assertions enabled."""
from hashlib import sha256
from pathlib import Path
assert __debug__
shared=Path.cwd().name=='shared'
print('# Dynamic extent table on expanded Z80 emulators, '+Path.cwd().name+'\n')
print('| Profile | Test | Assembled (B) | Scratch in slot (B) | Spare (B) | Guest result | 63 KiB runs |')
print('|---|---|---:|---:|---:|---|---:|')
hashes=[]
for mode,size in [('cp63',512 if shared else 503),('rc63',505 if shared else 495)]:
    for case in (('single','eight') if shared else ('single','eight','alias')):
        tag=f'boot-{case}-{mode}'
        lines=Path(tag+'.txt').read_text().splitlines()
        log=Path(tag+'.log').read_bytes()
        assert lines[1:3]==['units 65536',f'size {size}']
        big=log.count(b'PASS 64512 through FCFFh')
        if case=='alias':
            assert lines[-1]=='ALIAS DETECTED' and log.count(b'MMS FAIL')==1
            assert big==0 and b'MMS PASS' not in log
            result='Alias detected'
        else:
            assert lines[-1]=='PASS '+tag
            assert log.count(b'MMS PASS')==4 and b'MMS FAIL' not in log
            assert b'TPA 64512 bytes' in log and big==2
            result='Pass'
        scratch=7 if mode=='rc63' else 0
        print(f'| {mode} | {case} | {size} | {scratch} | {512-size-scratch} | {result} | {big} |')
        hashes.extend([lines[0],sha256(log).hexdigest()+'  '+tag+'.log'])
print('\n## Disk, emulator and original terminal capture hashes\n\nTiming can change console hashes.\n\n~~~')
print(*hashes,sep='\n')
print('~~~')
