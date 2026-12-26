"""Run from tools/studies. Arguments are the full and probe run prefixes."""
from pathlib import Path
from hashlib import sha256
import sys,re

assert __debug__
main,probe=sys.argv[1:]
for v in ('cp','rc'):
 def folder(name):return Path(f'integrate-{name}-{v}-single-fit')/v
 def read(name,suffix):return (folder(name)/f'boot-study-{v}63.{suffix}').read_bytes()
 for file in ['resident.mac','overlay.mac','fdf.bin','load.mac','dispatch.mac','prefix.mac','size.py']:
  data=(folder(main)/file).read_bytes()
  assert data==(folder(probe)/file).read_bytes()
  if file in ('resident.mac','fdf.bin','overlay.mac'):print(v,file,sha256(data).hexdigest())
 listing=read(main,'resident.lst').decode()
 def addr(key):
  return int(re.search(r'^([a-f0-9]{4}) .* '+key+':',listing,re.M)[1],16)
 assert addr('DATA0')==1024 and addr('DISPATCH')==0x4a3
 assert addr('PRECHECK')==0x3b0 and addr('ENDMOVE')<=1024
 end=addr('TEMPLATE')+(106 if v=='cp' else 98)
 gap=(0x13b8 if v=='cp' else 0x1400)-end
 assert gap>=0
 print('prefix',addr('ENDMOVE')-944,'temporary copy',addr('ENDMOVE')-addr('MOVER'),'service end',hex(end),'gap',gap)
 for name in (main,probe):
  log=read(name,'log')
  assert b'MMS FAIL' not in log and b'BUFFER FAIL' not in log
  assert log.count(b'PASS 64512 through FCFFh')==(4 if name==main else 1)
  if name==main:
   for msg,n in [(b'MMS PASS',6),(b'FDF PASS',4),(b'Both lines returned.',4),(b'IDS PASS',20),(b'ROW PASS',6)]:
    assert log.count(msg)==n
  else:assert log.count(b'BUFFER PASS')==2
 rows=[tuple(map(int,line.split()[:4])) for line in read(probe,'trace').splitlines()]
 seen=[r for r in rows if 206<=r[0]<=216]
 assert [r[0] for r in seen]==[212,213,214,215]*7+[216]+list(range(206,212))*2
 print('4 KiB start / WRITE / READ in T-states including marker')
 for k,start in enumerate([0x1001,0x3fff,0x7ffe,0x8ffd,0x9001,0xb001,0xbfff]):
  print(f'{start:04X}',seen[k*4+1][1],seen[k*4+3][1])
 coverage=set()
 for i,(start,stop) in enumerate([(256,0xe000),(0xb000,0xfd00)]):
  coverage.update(range(start,stop))
  print(f'{start:04X}..{stop-1:04X}',stop-start,'bytes WRITE / READ',seen[31+i*6][1],seen[33+i*6][1])
 assert coverage==set(range(256,0xfd00))
 print('PASS',v,len(coverage),'unique bytes per direction')
