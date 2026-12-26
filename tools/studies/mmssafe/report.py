"""Check the version cases and reuse the complete integration checks."""
from pathlib import Path as P
from hashlib import sha256
import sys,os,re
assert __debug__
d=P(os.environ['SAFE'])
digest=sha256((d/'detect.bin').read_bytes()).hexdigest()
for n in 'cp22 cp3 cpstd rc22 rc3 rcstd'.split():
 for suffix in (['out','rc'] if n=='rcstd' else ['out']):
  log=(d/(n+'.'+suffix)).read_text()
  assert digest in log and 'PASS '+n in log and log.count('DISC skipped')==2
  print(suffix,*log.splitlines()[:3], 'skipped twice')
script=P('mms180/report.py').read_text()
script=script.replace('adapter,extra,strict,sweep=sys.argv[1:]',"extra,strict='safeextra','safestrict'").replace('[adapter,extra,strict]','[extra,strict]').replace('[extra,adapter,strict]','[extra,strict]')
script=script[:script.index(' if not (folder(sweep')]
script=script.replace('  assert output==expect,output',"""  assert output[::2]==[b'skipped']*len(expect) and output[1::2]==expect,output
  assert sha256((folder(run,v)/'detect.bin').read_bytes()).hexdigest()==digest
  assert data.count(b'PASS 64512')==(1 if run==extra else 4)
  if run==strict:
   for file in ('core.mac','install.mac','size.py','resident.mac'):
    assert (folder(run,v)/file).read_bytes()==(folder('dis4',v)/file).read_bytes()
   print('Same source as strict Function 180 kernel and installer, four BIG passes')
""")
exec(compile(script,'report','exec'))
