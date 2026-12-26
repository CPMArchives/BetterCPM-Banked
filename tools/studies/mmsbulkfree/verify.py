"""Check actual guest markers, assembler layout and two-cycle timing repeatability."""
from pathlib import Path
import sys
assert __debug__
v,mode=sys.argv[1:]
assert v in ('cp','rc') and mode in ('bulk','control')
base='boot-study-'+v+'63'
log=Path(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==2
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
asm=Path(base+'.lst').read_text()
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in asm.splitlines())
assert ('LD A,127' in asm)==(mode=='control')
rows=[s for s in Path(base+'.trace').read_text().splitlines() if int(s.split()[0])>=239]
assert [int(s.split()[0]) for s in rows]==[240,241,244,239,241,245,246,247,248,247,248,247,248,249]*2
times=[int(s.split()[1]) for s in rows if int(s.split()[0]) in (241,248)]
assert times[:5]==times[5:]
print(v,mode, 'two verified cycles, exit small/full then FREEALL 0/1/254',*times[:5])
print(*rows,sep='\n')
