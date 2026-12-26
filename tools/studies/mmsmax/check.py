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
assert ('MXWALK:' in lib)==(variant!='scan')
assert ('MXNODEBT:' in lib)==(variant=='tail')
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if 210<=int(s.split()[0])<=239]
assert [i for i,t in rows]==list(range(210,240))*2
seq=[t for i,t in rows if i%2]
assert seq[:15]==seq[15:]
print(v,variant,'verified',*seq[:15])
