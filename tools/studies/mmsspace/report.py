from pathlib import Path
assert __debug__
raw=[]
mode=Path('layout').read_text().strip()
gain={'pack':31,'short':127,'move':511,'base':0}[mode]
moved=480 if mode=='move' else 0
print('# Storage layout '+mode+' · isolated guest results\n')
print('| Profile | Fixed bytes | 0800h window used | Contiguous free | Relocated | Net saved | Guest suite T | Pair T | Pair and 4096-byte scan T |')
print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for name in ('cp','dma','rc'):
 p=Path(name)
 tag='boot-study-'+('rc63' if name=='rc' else 'cp63')
 lines=(p/'study.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag and lines[1]=='units 65536'
 kernel=int(lines[2].split()[1])+(7 if name=='rc' else 0)
 bank,overlay=map(int,lines[4].split()[1:4:2])
 assert kernel<=512 and bank<=2048 and overlay+(0 if name=='rc' else 22)<=128
 log=(p/(tag+'.log')).read_bytes()
 assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
 for msg in (b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Image offline',b'Z80HDB USB test disk'):
  assert log.count(msg)>=2
 alias=(p/(tag.replace('study','alias')+'.log')).read_bytes()
 assert alias.count(b'MMS PASS')==2 and alias.count(b'MMS FAIL')==1
 assert (p/'alias.txt').read_text().splitlines()[-1]=='ALIAS DETECTED'
 trace=(p/(tag+'.trace')).read_text()
 rows=[r.split() for r in trace.splitlines()]
 assert [int(r[0]) for r in rows]==[204,201,202,201,202,201,232,233,230,231,202]*2
 assert all(r[2:4]==['0','0'] for r in rows if r[0]=='201')
 for i in [2,13]:assert rows[i][4:]==['0800',format(2047+bank,'04x')]
 assert bank+gain==dict(cp=2047,dma=2046,rc=2007)[name]
 assert rows[2][1]==rows[13][1]
 listing=(p/(tag+'.resident.lst')).read_text()
 assert '0ba5 ' in next(l for l in listing.splitlines() if 'STAGE: ' in l)
 if moved:
  for addr,label in [('1e00','TABLE'),('1f00','SAVED'),('1f80','SHADOW')]:
   assert any(l.startswith(addr+' ') and label+' EQU' in l for l in listing.splitlines())
 def time(marker):
  (t,)={int(r[1])-18 for r in rows if int(r[0])==marker}
  return t
 print(f'| {name} | {kernel} | {bank} | {2048-bank} | {moved} | {gain-moved} | {rows[2][1]} | {time(231)} | {time(233)} |')
 raw.extend([name,*lines[:6],trace])
print('\nTwo cycles per profile agreed. All three negative alias controls detected the fault. Each interval includes caller checks. Raw marker measurements include 18 T-states removed only for the pair and scan columns.\n\n~~~')
print(*raw,sep='\n')
print('~~~')
