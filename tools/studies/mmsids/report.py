"""Summarize generated directories. Supply five run prefixes in README order."""
from pathlib import Path
import sys
from hashlib import sha256
from build_banked_floppies import FORMATS

assert __debug__ and len(sys.argv)==6
for platform in ['cp','rc']:
 for mode,prefix in zip(['full','compare','extra','stock','stride'],sys.argv[1:]):
  path=Path('integrate-'+prefix+'-'+platform+'-single-fit')/platform
  base=path/('boot-study-'+platform+'63')
  log=base.with_suffix('.log').read_bytes()
  trace=base.with_suffix('.trace').read_text().splitlines()
  image=(path/'fdf.bin').read_bytes()
  size=412 if mode=='stride' else 403
  assert len(image)==512 and image[size:]==bytes([165])*(512-size)
  print(platform,mode,'FDF SHA256',sha256(image).hexdigest())
  assert b'MMS FAIL' not in log and b'IDS FAIL' not in log
  assert log.count(b'IDS PASS')==dict(full=20,extra=3,stride=3).get(mode,0)
  if mode=='full':
   assert log.count(b'FDF PASS')==log.count(b'Both lines returned.')==4
   assert log.count(b'ROW PASS')==6 and log.count(b'MMS PASS')==6
   assert log.count(b'PASS 64512 through FCFFh')==4
   rows=[l for l in trace if l.startswith('202 ') and l.endswith('0200 0392')]
   assert len(rows)==30
   print('First and last track by format. Marker, T-states, reads, writes, low, high')
   for name,line in zip(FORMATS,rows[1:21]):print(name,line)
   print('Image passes', [line.split()[1] for line in rows if int(line.split()[1])>1000000])
  if mode in ('extra','stride'):
   assert log.count(b'PASS 64512 through FCFFh')==1
   assert log.count(b'Drive assignments saved')==1
   assert log.count(b'MMS PASS')==2 and log.count(b'ROW PASS')==(mode=='extra')
  if mode=='compare':assert log.count(b'ROWS SAME')==5
  if mode=='stock':assert b'Incompatible device or format. Assignment unchanged.' in log
  print('PASS',platform,mode)
