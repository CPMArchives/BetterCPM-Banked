from pathlib import Path as P
import sys
assert __debug__
v,variant=sys.argv[1:]
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
asm=P(base+'.lst').read_text()
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in asm.splitlines())
lib=P(base+'.resident.lst').read_text()
assert ('SETTAIL:' in lib)==(variant!='base')
assert ('FASTFREE:' in lib)==(variant in ('fast','tuned'))
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if int(s.split()[0])>=230]
assert [i for i,t in rows]==(list(range(230,238))+[244,245]+list(range(238,244))+list(range(246,253)))*2
times=[t for i,t in rows if i in (231,232,234,236,242,245,239,240,247,248,250,251)]
assert times[:12]==times[12:]
print(v,variant,'two verified cycles, T-states',*times[:12])
