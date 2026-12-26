"""From tools/studies use report.py dis2 dis3 dis4 dis5."""
from pathlib import Path as P
from hashlib import sha256
import re,sys,os
assert __debug__
adapter,extra,strict,sweep=sys.argv[1:]
def folder(run,v):return P(f'integrate-{run}-{v}-single-fit')/v
def read(run,v,ext):return (folder(run,v)/('boot-study-'+v+'63.'+ext)).read_bytes()
def decode(run,v):
 rows=read(run,v,'trace').decode().splitlines()
 keep=[];groups=[];i=0
 while i<len(rows):
  if rows[i].startswith('235 ') and i+109<len(rows) and rows[i+109].startswith('236 '):
   digits=[int(row.split()[0])-216 for row in rows[i+1:i+109]]
   assert all(0<=d<16 for d in digits)
   words=''.join(format(d,'x') for d in digits)
   groups.append([words[k:k+12] for k in range(0,108,12)])
   i+=110
  else:
   keep.append(rows[i]);i+=1
 return groups,keep
for name in ('detect.bin','query.bin'):
 hashes={sha256((folder(run,v)/name).read_bytes()).hexdigest() for run in [adapter,extra,strict] for v in ['cp','rc']}
 assert len(hashes)==1
 print(name,hashes.pop())
for v in ['cp','rc']:
 print(v)
 base,unused=decode(extra,v)
 expected='220000220000 000000000000 000000004d53 000000004d52 000000004c53 00000000ffff 000000004d53 010000010000 000000000000'.split()
 assert base[0]==expected and len(base)==4
 def changed(ver):
  return expected[:2]+['00a54d4d'+ver]+expected[3:]
 assert base[2:]==[changed('0107'),changed('0200')]
 assert base[1][2]=='23d1d1234d53'
 print('A B HL DE hex by case 12,180 zero/key/two near misses/FFFF,183,181,25')
 print('factory',*expected)
 print('published',*changed('0100'))
 banner=None
 for run in [extra,adapter,strict]:
  data=read(run,v,'log').replace(b'\r',b'')
  output=re.findall(rb'DISC ([^\n]+)',data)
  expect=[b'unavailable',b'API 1.0',b'API 1.0']*2
  if run==extra:expect=[b'unavailable',b'unavailable',b'API 1.x',b'unsupported major']
  assert output==expect,output
  blocks=re.findall(rb'BetterCP/M Banked 1.1   [^\n]+\n+TPA available: 63K',data)
  assert len(blocks)==len(expect) and len(set(blocks))==1,blocks
  if banner is None:banner=blocks[0];print(banner)
  assert all(block==banner for block in blocks)
  print(run,output)
  if run==extra:continue
  groups,keep=decode(run,v)
  assert groups==[expected,changed('0100'),changed('0100')]*2
  assert data.count(b'FDF PASS')==4 and data.count(b'IDS PASS')==20 and data.count(b'Both lines returned.')==4
  # Remove only validated, framed register captures before parent checks.
  script=P('mmsintegrate/check.py').read_text().replace('0x13b8 if cp else 0x1400','0x15b8 if cp else 0x1600')
  script=script.replace("P(base+'.trace').read_text().splitlines()","keep")
  cwd=P.cwd()
  try:
   os.chdir(folder(run,v));sys.argv=['check.py',v,'single']
   exec(compile(script,'check.py','exec'),dict(keep=keep))
  finally:os.chdir(cwd)
 if not (folder(sweep,v)/('boot-study-'+v+'63.log')).exists():raise ValueError('sweep missing')
 assert read(sweep,v,'log').count(b'SWEEP PASS')==2
 for file in ['core.mac','install.mac','size.py','resident.mac']:
  assert (folder(strict,v)/file).read_bytes()==(folder(sweep,v)/file).read_bytes()
 print('PASS 65536 DE values before and after install')
