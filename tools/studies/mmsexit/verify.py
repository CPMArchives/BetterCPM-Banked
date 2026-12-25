"""Check both OS exits twice, including after COLD."""
from pathlib import Path
import sys
assert __debug__
tag='boot-study-'+sys.argv[1]+'63'
log=Path(tag+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==2
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
rows=[l for l in Path(tag+'.trace').read_text().splitlines() if int(l.split()[0]) < 32 or int(l.split()[0])>=239]
assert [int(l.split()[0]) for l in rows]==[240,14,241,244,239,14,241,245]*2,rows
print(tag,'verified. Exit markers and stack high-water samples')
print(*rows,sep='\n')
