from pathlib import Path
from hashlib import sha256
assert __debug__
print('# Integrated gateway results\n')
print('| Guest | Bank 0 used | Entry | Borrowed code | Storage use | Gap | BIG runs | Alias control |')
print('|---|---:|---:|---:|---:|---:|---:|---|')
timings=[]
details=[]
def read(path,tag):
 log=(path/(tag+'.log')).read_bytes()
 trace=(path/(tag+'.trace')).read_text().splitlines()
 details.extend([str(path)+' '+tag+' console '+sha256(log).hexdigest(),*trace,''])
 return log,[line.split() for line in trace]
for m in ['cp63','rc63']:
 tag='boot-study-'+m
 lines=Path('study-'+m+'.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag
 details.append(lines[0])
 log,rows=read(Path('.'),tag)
 fixed=int(lines[2].split()[1])+(7 if m=='rc63' else 0)
 bank,overlay=map(int,lines[3].split()[1:4:2])
 assert bank<=2048 and fixed<=512 and overlay+(22 if m=='cp63' else 0)<=128
 assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
 for msg in [b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Z80HDB USB test disk',b'PROBE    COM',b'Image offline',b'Erase?']:
  assert log.count(msg)>=2,msg
 assert [int(row[0]) for row in rows]==[204,201,202,201,202,201,202]*2
 for i in (1,3,5,7,8,10,12):assert rows[i][2:4]==['0','0']
 for i in (2,9):assert rows[i][4:]==['0800',format(2047+bank,'04x')]
 a,_=read(Path('.'),'boot-alias-'+m)
 assert a.count(b'MMS PASS')==2 and a.count(b'MMS FAIL')==1
 assert Path('alias-'+m+'.txt').read_text().splitlines()[-1]=='ALIAS DETECTED'
 print(f'| {m} | {fixed} | 6 | {overlay} | {bank} | {2048-bank} | 2 | detected |')
 for profile in ['old','new']:
  log,rows=read(Path(profile),tag)
  assert Path(profile,m+'.txt').read_text().splitlines()[-1]=='PASS '+tag
  assert log.count(b'MMS PASS')==2 and b'MMS FAIL' not in log
  values=[int(row[1])-18 for row in rows if row[0] in ('212','214')]
  assert len(values)==2
  timings.append((m,profile,*values))
print('\n## Aligned 4096-byte transfers\n')
print('| Guest | Version | Read T-states | Write T-states | Read ms | Write ms |')
print('|---|---|---:|---:|---:|---:|')
for m,v,r,w in timings:print(f'| {m} | {v} | {r} | {w} | {r/7372:.2f} | {w/7372:.2f} |')
print('\n## SHA-256 and raw intervals\n\nMarker, elapsed T-states, watched reads and writes, minimum and maximum offsets in hex. Boot and console timing can vary.\n\n~~~')
print(*details,sep='\n')
print('~~~')
