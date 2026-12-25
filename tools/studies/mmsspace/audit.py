"""Read the second monitor runs in a separate directory."""
from pathlib import Path
assert __debug__
print('# Storage bank low and tail monitor\n')
for name in ('cp','rc'):
 tag='boot-study-'+name+'63'
 p=Path(name)
 lines=(p/'study.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag
 trace=(p/(tag+'.trace')).read_text()
 rows=[r.split() for r in trace.splitlines()]
 assert [int(r[0]) for r in rows]==[204,201,202,201,202,201,232,233,230,231,202]*2
 assert all(r[2:4]==['0','0'] for r in rows if r[0]=='201')
 for i in [2,13]:assert rows[i][4:]==['1e00','1fff']
 print('## '+name+'\n\n~~~')
 print(*lines[:6],trace,sep='\n')
 print('~~~')
 if name=='cp':print()
