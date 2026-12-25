from pathlib import Path as P
import sys
assert __debug__
v,variant=sys.argv[1:]
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in P(base+'.lst').read_text().splitlines())
lib=P(base+'.resident.lst').read_text()
assert ('SPEND:' in lib)==(variant!='base')
assert ('SLAST:' in lib)==(variant in ('roll','quick','stress'))
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if 210<=int(s.split()[0])<=253]
keys=list(range(210,232))+[248,249,232,233,234,235,250,251,252,253]+list(range(236,248))
if variant=='stress':keys=list(range(210,224))
assert [i for i,t in rows]==keys*2
seq=[t for i,t in rows if i%2]
assert seq[:len(keys)//2]==seq[len(keys)//2:]
print(v,variant,'verified',*seq[:len(keys)//2])
