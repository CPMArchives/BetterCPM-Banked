"""Verify two complete boots, application evidence and measured time intervals."""
from pathlib import Path
import sys
assert __debug__
v=sys.argv[1]
assert v in ('cp','rc')
base='boot-study-'+v+'63'
log=Path(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==2
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
asm=Path(base+'.lst').read_text()
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in asm.splitlines())
assert '21 00 0d' in asm
lib=Path(base+'.resident.lst').read_text()
assert 'LD DE,320' in lib and 'LD (VACHI),A' in lib
rows=[s.split() for s in Path(base+'.trace').read_text().splitlines() if int(s.split()[0])>=239]
seq=[240,241,244,239,241,245,246,247,248,247,248,247,248,249]
if 'control' not in sys.argv:seq += [250,251,252,253]
assert [int(s[0]) for s in rows]==seq*2
times=[int(s[1]) for s in rows if int(s[0]) in (241,248,251,252,253)]
n=len(times)//2
assert times[:n]==times[n:]
print(v,'two cycles verified, T-states',*times[:n])
