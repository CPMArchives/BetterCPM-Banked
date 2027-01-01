"""Pair the final single-owner trial with the PR 144 and 1.5 observations."""
import csv,json,subprocess,sys,zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
if not __debug__: raise SystemExit('Assertions required')
here=Path(__file__).resolve().parent
data=Path('docs/engineering/evidence/ccp16-owner')
lab,dst=map(Path,sys.argv[1:])
def rows(path):
 with path.open() as f: return list(csv.DictReader(f))
with TemporaryDirectory() as td:
 w=Path(td)
 with zipfile.ZipFile(data/'observations.zip') as archive:
  for code in ('cp','rc'):
   (w/('control.'+code)).write_bytes(archive.read('out/control.'+code))
   for test in ('trial','full','mutation'):
    name=test+'.'+code
    (w/name).write_bytes((lab/name).read_bytes())
 subprocess.run([sys.executable,'-B',here.parent/'owner/results.py',w,w/'pairs'],check=True)
 old,new=rows(data/'paired.csv'),rows(w/'pairs')
assert len(old)==len(new)==272
combined=[]
for x,y in zip(old,new):
 assert all(y[k]==v for k,v in x.items() if not k.startswith('trial_'))
 record={k.replace('trial_','owner_'):v for k,v in x.items()}
 record.update({k.replace('trial_','single_'):v for k,v in y.items() if k.startswith('trial_')})
 combined.append(record)
with dst.open('w',newline='') as f:
 out=csv.DictWriter(f,fieldnames=list(combined[0]),lineterminator='\n')
 out.writeheader()
 out.writerows(combined)
for base in ['release','owner']:
 for metric in ('transfer_bytes','dispatch_T','mappings','gap_T'):
  diff=[int(d['single_'+metric])-int(d[base+'_'+metric]) for d in combined if d['single_'+metric]]
  print(base,metric,'lower/equal/higher',sum(x<0 for x in diff),diff.count(0),sum(x>0 for x in diff),'max delta',max(diff))
