"""Run after completing each pair of normal and fresh guest studies."""
from pathlib import Path
assert __debug__
for profile in ('cp','rc'):
 for fresh in (False,True):
  p=Path(('strict' if fresh else '')+profile)
  tag='boot-study-'+profile+'63'
  out=(p/'x').read_text()
  assert out.rstrip().endswith('PASS '+tag)
  log=(p/(tag+'.log')).read_bytes()
  assert b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
  assert log.count(b'PASS 64512 through FCFFh')==(1 if fresh else 2)
  assert log.count(b'MMS PASS')==(1 if fresh else 6)
  if not fresh:
   for marker in (b'Drive assignments saved',b'Image offline',b'Z80HDB USB test disk'):
    assert log.count(marker)>=2
  trace=(p/(tag+'.trace')).read_text()
  rows=[l.split() for l in trace.splitlines()]
  ticks=lambda i:[int(r[1]) for r in rows if int(r[0])==i]
  for i in (225,226,227):
   assert len(ticks(i))==(1 if fresh else 2) and len(set(ticks(i)))==1
  assert 'size '+('492' if profile=='rc' else '512')+'\n' in out
  assert 'bank '+('1975' if profile=='rc' else '2015')+' ' in out
  print('## '+str(p)+'\n\n~~~')
  print(out,trace,'~~~\n',sep='')
