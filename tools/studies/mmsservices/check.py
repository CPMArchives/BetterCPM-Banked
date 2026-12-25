from pathlib import Path
from hashlib import sha256
import re
assert __debug__
print('# Q5 isolated guest results\n')
print('| Profile | Fixed bytes incl. scratch | Service code | Data | Probe COM | Guest passes | BIG bytes |')
print('|---|---:|---:|---:|---:|---:|---:|')
hashes=[]
for mode in ['cp63','rc63']:
 tag='boot-study-'+mode
 lines=Path(mode+'.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag
 log=Path(tag+'.log').read_bytes()
 assert log.count(b'MMS PASS')==2 and b'MMS FAIL' not in log
 assert b'TPA 64512 bytes' in log and b'PASS 64512 through FCFFh' in log
 listing=Path(tag+'.probe.lst').read_text()
 def symbol(name):
  return int(re.search(r'^([0-9a-fA-F]{4}) .*?\b'+name+':',listing,re.M)[1],16)
 for op in 'ALLOC RESERVE FREE QUERY INFO READ WRITE FILL COPY RESIZE FREEALL TRANSFER'.split():
  assert re.search(r'CALL '+op+r'\s*$',listing,re.M)
 resident=int(lines[2].split()[1])+(7 if mode=='rc63' else 0)
 assert resident<=512
 print('|',mode,'|',resident,'|',symbol('DATA0')-symbol('ALLOC'),'|',symbol('LAST')-symbol('DATA0'),'|',lines[3].split()[1],'| 2 | 64512 |')
 hashes.extend([lines[0],tag+' console '+sha256(log).hexdigest()])
print('\n## SHA-256 provenance\n\nTerminal hashes may vary with timing.\n\n~~~')
print(*hashes,sep='\n')
print('~~~')
