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
assert ('REMEMBER:' in lib)==(x in ('tight','proof','lean','repeat'))
assert ('RCOUNT EQU STAGE' in lib)==(x in ('wide','packed','regress'))
start=int(re.search(r'^([0-9a-f]{4}) .*TEMPLATE:',lib,re.M)[1],16)
used=start-2048+(105 if v=='cp' else 98)
assert used==2992+(v=='rc')+dict(lean=0,repeat=0,tight=20,proof=20,packed=-7,wide=0,regress=0)[x]
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if 210<=int(s.split()[0])<=253]
keys=list(range(210,228))
if x in ('proof','regress','repeat'):
 keys=list(range(210,232))+[248,249,232,233,234,235,250,251,252,253]+list(range(236,248))
assert [i for i,t in rows]==keys*2
seq=[t for i,t in rows if i%2]
assert seq[:len(keys)//2]==seq[len(keys)//2:]
print(v,x,used,'verified',*seq[:len(keys)//2])
