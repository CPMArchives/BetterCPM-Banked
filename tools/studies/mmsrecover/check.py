from pathlib import Path as P
import sys
assert __debug__
v,k=sys.argv[1:]
u=k in ('undo','late')
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==4 and b'MMS FAIL' not in log
asm=P(base+'.lst').read_text()
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in asm.splitlines())
lib=P(base+'.resident.lst').read_text()
assert ('LOGWRITE:' in lib)==u
seq=[230,231,232]+[235]*u+[201,202,203,204,205,209,213]+[207,208,214]*u+[210,233]+[234]*u+[250,251,201,252,253 if u else 254,202]
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines()]
rows=rows[rows.index(next(r for r in rows if r[0]==230)):]
for _ in range(2):
 i=next(i for i,r in enumerate(rows) if r[0]==230)
 assert [r[0] for r in rows[i:i+len(seq)]]==seq
 rows=rows[i+len(seq):]
assert not rows
times=[int(s.split()[1]) for s in P(base+'.trace').read_text().splitlines() if int(s.split()[0]) in (231,232,251)]
assert len(times)==6 and times[:3]==times[3:]
print(v,k,'two cycles verified, 32 ALLOC, FREEALL, transfer to BIOS reentry T-states',*times[:3])
