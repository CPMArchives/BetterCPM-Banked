"""Check guest outputs and watched intervals. Use assertions."""
from pathlib import Path
from hashlib import sha256
import re
assert __debug__
print('# Storage-bank service residence\n')
print('| Mode | Fixed slot B | Service bytes | Caller gate B | Installer B | Check client B | Live BIG runs |')
print('|---|---:|---:|---:|---:|---:|---:|')
details=[]
for m in ('cp63','rc63'):
 tag='boot-study-'+m
 lines=Path(m+'.txt').read_text().splitlines()
 log=Path(tag+'.log').read_bytes()
 assert lines[-1]=='PASS '+tag
 assert log.count(b'MMS PASS')==4 and b'MMS FAIL' not in log
 assert b'TPA 64512 bytes' in log
 for msg in [b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Z80HDB USB test disk',b'PROBE    COM',b'Image offline',b'Erase?']:
  assert log.count(msg)>=2,msg
 trace=Path(tag+'.trace').read_text().splitlines()
 rows=[line.split() for line in trace]
 assert [int(row[0]) for row in rows]==[204,201,202,201,202]*2
 for i in [1,3,5,6,8]:
  assert rows[i][2:4]==['0','0']
 for i in [2,7]:
  assert rows[i][4:]==['0800','0da4'] and int(rows[i][3])>=1445
 for i in [4,9]:
  assert int(rows[i][2])>0 and int(rows[i][3])>0
 listing=Path(tag+'.resident.lst').read_text()
 for a,k in [('0800','ALLOC'),('0b7e','DATA0'),('0ca5','TABLE'),('0da5','LAST')]:
  assert re.search('^'+a+' .*'+k+':',listing,re.M)
 fixed=int(lines[2].split()[1])+(7 if m=='rc63' else 0)
 _,resident,_,gate,_,inst,_,client=lines[3].split()
 assert fixed<=512 and int(client)<894 and int(resident)==1445
 print(f'| {m} | {fixed} | {resident} | {gate} | {inst} | {client} | 2 |')
 details.extend([lines[0],tag+' console '+sha256(log).hexdigest(),*trace,''])
print('\n## SHA-256 provenance and intervals\n\nRows show marker, T-states since previous marker, watched reads and writes, lowest and highest offset in hex. Boot and console timing can vary.\n\n~~~')
print(*details,sep='\n')
print('~~~')
