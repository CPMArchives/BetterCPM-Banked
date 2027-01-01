"""Archive replay inputs only, including the final selectors comparison."""
import sys,zipfile
from pathlib import Path
lab,dest=map(Path,sys.argv[1:])
names=['negative.cp','negative.rc','trial.cp','trial.rc','equiv.txt','out/selectors.txt']
for v in ('trial','quick-trial','once'):
 names.append(v+'.timer')
 for k in ((63,62) if v=='trial' else (63,)):
  for rate in (144,29):
   names.append(f'{v}-{k}-{rate}.log')
with zipfile.ZipFile(dest/'observations.zip','w') as z:
 for name in names:
  data=(lab/name).read_bytes()
  assert data and b'/Users/' not in data and b'Traceback' not in data
  z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
