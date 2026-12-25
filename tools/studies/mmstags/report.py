from pathlib import Path
assert __debug__
mode=Path('mode').read_text().strip()
delta={'bare':0,'B':364,'E':106}[mode]
raw=[]
print('# Guest measurements — '+mode+'\n')
print('| Profile | Fixed | Service | Free | ALLOC | QUERY | FILL | READ | TRANSFER | FREE | 64 pairs | MAP pair | Stale QUERY |')
print('|---|'+'---:|'*12)
for v in ('cp','dma','rc'):
 p=Path(v)
 tag='boot-study-'+('rc63' if v=='rc' else 'cp63')
 lines=(p/'study.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag and lines[1]=='units 65536'
 kernel=int(lines[2].split()[1])+(7 if v=='rc' else 0)
 info=next(l for l in lines if l.startswith('bank '))
 bank,overlay=map(int,info.split()[1:4:2])
 assert kernel==(499 if v=='rc' else 512)
 assert bank==dict(cp=1626,dma=1625,rc=1586)[v]+delta
 assert bank<=2048 and overlay+(0 if v=='rc' else 22)<=128
 log=(p/(tag+'.log')).read_bytes()
 assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
 for msg in (b'PASS 64512 through FCFFh',b'Drive assignments saved',b'Image offline',b'Z80HDB USB test disk'):
  assert log.count(msg)>=2
 alias=(p/(tag.replace('study','alias')+'.log')).read_bytes()
 assert alias.count(b'MMS PASS')==2 and alias.count(b'MMS FAIL')==1
 assert (p/'alias.txt').read_text().splitlines()[-1]=='ALIAS DETECTED'
 trace=(p/(tag+'.trace')).read_text()
 rows=[r.split() for r in trace.splitlines()]
 start=240 if v=='dma' else 220
 probes=[] if mode=='bare' else [start,start+1,start+2,start+(3 if mode=='B' else 4)]
 cycle=[204,201,202,201,*range(210,219),*probes,202,201,232,233,230,231,202]
 assert [int(r[0]) for r in rows]==cycle*2
 assert all(r[2:4]==['0','0'] for r in rows if r[0]=='201')
 for i in [2,len(cycle)+2]:assert rows[i][4:]==['0800',format(2047+bank,'04x')]
 listing=(p/(tag+'.resident.lst')).read_text()
 assert '0ba5 ' in next(l for l in listing.splitlines() if 'STAGE: ' in l)
 assert 'WIDTH:  DB 32' in listing
 if delta:
  assert 'CP (IX+1)' in listing and ('HISTORY: DS 255' if mode=='B' else 'HISTORY: DB 0') in listing
 def time(marker):
  a,b=[int(r[1])-18 for r in rows if int(r[0])==marker]
  assert a==b and a>0
  return a
 values=[v,kernel,bank,2048-bank,*map(time,[211,212,213,214,215,217,218,231]),time(start+1) if delta else '—']
 print('| '+' | '.join(map(str,values))+' |')
 raw.extend([v,*lines[:lines.index(info)+2],trace])
print('\nBytes and guest T-states. Each reported interval removes 18 T for the ending marker. Both cycles agreed on timed operations. All three page alias controls detected the injected fault.\n\n~~~')
print(*raw,sep='\n')
print('~~~')
