"""Run after the six positive tests. Use python3 without -O."""
from pathlib import Path
from hashlib import sha256
assert __debug__
print('# Z80 results for 16-bit identifiers and 128-byte units\n')
print('| Target | Case | Units | Payload KiB | Resident bytes | Spare | MMS passes | 63 KiB executions |')
print('|---|---|---:|---:|---:|---:|---:|---:|')
hashes=[]
for mode,size in [('cp63',496),('rc63',482)]:
    for case,n in [('stock',512),('budget',9984 if mode=='cp63' else 11520),('expanded',16384)]:
        name='boot-'+case+'-'+mode
        lines=Path(name+'.txt').read_text().splitlines()
        raw=Path(name+'.log').read_bytes()
        assert lines[1:3]==['units '+str(n),'size '+str(size)]
        assert lines[-1]=='PASS '+name
        assert b'MMS FAIL' not in raw and raw.count(b'MMS PASS')==3
        assert b'TPA 64512 bytes' in raw and raw.count(b'PASS 64512 through FCFFh')==2
        print(f'| {mode} | {case} | {n} | {n//8} | {size} | {512-size} | 3 | 2 |')
        hashes.extend([lines[0],sha256(raw).hexdigest()+'  '+name+'.log'])
print('\nMMS passes cover first fill and verification, recheck and release after BIG, then a free count check after cold boot.\n')
print('## Input, emulator and original console capture hashes\n\nTiming may change capture hashes.\n\n~~~')
print(*hashes,sep='\n')
print('~~~')
