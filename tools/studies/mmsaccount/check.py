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
assert ('COMPARE:' in lib)==(variant=='audit')
assert ('BITPAGE:' in lib)==(variant in ('scan','audit'))
assert ('DIRSUM:' in lib)==(variant!='count')
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if int(s.split()[0])>=220]
keys=[230,220,221,231,232,233,234,235,236,237,244,245,222,223,238,224,225,226,227,239,228,229]+list(range(240,244))+list(range(246,252))+[222,223]*6+[252]
assert [i for i,t in rows]==keys*2
seq=[t for i,t in rows if i in (221,223,225,227,229,247,248,250,251)]
assert seq[:15]==seq[15:]
print(v,variant,'verified',*seq[:15])
