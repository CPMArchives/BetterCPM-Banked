"""Run from PR head with python3 -B. Match only actual post-command lines."""
import sys,re,tarfile,os,collections,hashlib,json,subprocess
from pathlib import Path
assert __debug__ and subprocess.check_output(['git','rev-parse','HEAD']).strip()==b'f5cea830a3cc5d681d9b9c10d241e3bb95b66fd3'
os.environ['EXPECTED_VERSION']='1.5.2'
sys.path.insert(0,'tools/association151/packages')
import target
assert target.version=='1.5.2'
root=Path('docs/releases/evidence/banked-1.5.2/runtime')
idx={i['path']:i['retained_sha256'] for i in json.loads((root/'log-index.json').read_bytes())}
totals=collections.Counter()
with tarfile.open(root/'runtime-logs.tar.gz') as t:
 for n in t.getnames():
  group=n.split('/')[0]
  if not n.endswith('.terminal') or group not in ('input-fixed','launcher-tests-v4','standalone-tests','shell-validation'):continue
  b=t.extractfile(n).read()
  assert hashlib.sha256(b).hexdigest()==idx[n]
  replies=re.findall(r'> (ver(?: /v)?) *\r+\n([^\r\n]+)',b.decode('latin1'))
  assert replies,n
  for cmd,line in replies:
   marker='BetterCP/M Banked '+target.version_pattern
   if group=='launcher-tests-v4' and (cmd=='ver /v' or 'extra-' in n or '-3.' in n or 'None-' in n):
    marker=target.version_pattern
   elif group in ('input-fixed','shell-validation'):
    marker=re.escape('BetterCP/M Banked '+os.getenv('EXPECTED_VERSION','1.5.1'))
   assert re.search(marker,line),(n,line)
   assert re.fullmatch(r'BetterCP/M Banked 1\.5\.2(?: +(?:cpmsim|RomWBW HBIOS))? *',line),(n,line)
   for bad in ['1x5.2','1.5x2','1x5x2','1.5.1','1.4']:
    assert not re.search(marker,line.replace('1.5.2',bad))
   totals[group,cmd]+=1
   print(n,cmd,line)
assert sum(totals.values())==55
print(sorted(totals.items()))
print('PASS',sum(totals.values()),'real replies and',5*sum(totals.values()),'negative controls')
