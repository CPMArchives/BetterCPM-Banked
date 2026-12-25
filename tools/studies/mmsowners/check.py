from pathlib import Path as P
import sys,re
assert __debug__
v,x=sys.argv[1:]
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in P(base+'.lst').read_text().splitlines())
lib=P(base+'.resident.lst').read_text()
start=int(re.search(r'^([0-9a-f]{4}) .*TEMPLATE:',lib,re.M)[1],16)
used=start-2048+(105 if v=='cp' else 98)
assert used<=(3014 if v=='cp' else 3072)
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if int(s.split()[0])>=206]
if x=="control":
 assert [i for i,t in rows]==([238,240]+[206,207]*16+[241]+[206,207]*16+[242])*2
 print(v,x,used,"stale scan detected, rescan and 127 owners verified twice")
 sys.exit(0)
if x in ('regression','batreg'):
 keys=list(range(210,232))+[248,249,232,233,234,235,250,251,252,253]+list(range(236,248))
 assert [i for i,t in rows]==keys*2
 seq=[t for i,t in rows if i%2]
 assert seq[:22]==seq[22:]
 print(v,x,used,'19 matched allocation boundaries twice')
else:
 n=dict(single=0,batch=16,page=255)[x]
 seq=[]
 for cycle in range(2):
  for first in range(210,236,2):
   assert rows.pop(0)[0]==first
   group=rows[:2*n+1]
   del rows[:2*n+1]
   assert [i for i,t in group]==[206,207]*n+[first+1]
   total=sum(t for i,t in group)
   peak=max(t for i,t in group if i==207) if n else total
   seq.append((total,peak))
 assert not rows and seq[:13]==seq[13:]
 print(v,x,used,*[f'{a}/{b}' for a,b in seq[:13]])
