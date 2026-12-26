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
script=script.replace('adapter,extra,strict,sweep=sys.argv[1:]',"extra,strict='sig0','sig1'").replace('[adapter,extra,strict]','[extra,strict]').replace('[extra,adapter,strict]','[extra,strict]')
script=script[:script.index(' if not (folder(sweep')]
script=script.replace('  assert output==expect,output',"""  assert output[::2]==[b'skipped']*len(expect) and output[1::2]==([b'skipped']*4 if run==extra else expect),output
  assert sha256((folder(run,v)/'detect.bin').read_bytes()).hexdigest()==digest
  assert data.count(b'PASS 64512')==(1 if run==extra else 4)
  if run==strict:
   for file in ('core.mac','install.mac','size.py','resident.mac'):
    assert (folder(run,v)/file).read_bytes()==(folder('dis4',v)/file).read_bytes()
   print('Same source as strict Function 180 kernel and installer, four BIG passes')
""")
parent_script=script
exec(compile(script,'report','exec'))
for v in ('cp','rc'):
 run='sig2' if v=='cp' else 'sig3'
 data=read(run,v,'log').replace(b'\r',b'')
 replies=re.findall(rb'DISC ([^\n]+)',data)
 assert replies==[b'unavailable',b'API 1.0']+[b'skipped',b'API 1.0']*4+[b'skipped',b'unavailable',b'API 1.0'],replies
 assert data.count(b'BIT FLIPPED')==9 and data.count(b'EDGES OK')==1
 assert b'PASS 64512' in data and sha256((folder(run,v)/'detect.bin').read_bytes()).hexdigest()==digest
 print(v,'PASS live corruption, restoration, cold reload, reinstall, BIG, edges',replies)
 for ext in ('old','log','fault'):
  log=(d/(v+'.'+ext)).read_text()
  if v=='rc' and ext=='fault':
   original=re.findall(rb'DISC ([^\n]+)',read('sig2','rc','log').replace(b'\r',b''))
   assert original==replies[:11]+[b'skipped'] and 'timeout waiting for DISC unavailable' in log
   print('RC without refresh FAILED to restore damaged marker via COLD',original)
   log=(d/'rc.3').read_text()
  assert 'PASS ' in log.splitlines()[-1]
  print(v,ext,*(x for x in log.splitlines() if x.startswith(('guard ','size ','boot-study-','PASS ','XSUB ','verified all image bytes'))),sep='\n')
print('RC full regression with cold refresh')
assert 'PASS boot-study-rc63' in (d/'rc.4').read_text().splitlines()[-1]
assert 'RC cold refresh 24 bytes' in (d/'rc.4').read_text()
exec(compile(parent_script.replace("'sig1'","'sig4'").replace("['cp','rc']","['rc']"),'repaired','exec'))
