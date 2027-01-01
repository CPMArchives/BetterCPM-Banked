"""Pack only specified emulator logs. No disks, host paths or executables."""
from pathlib import Path
import sys,zipfile
lab,out=map(Path,sys.argv[1:])
names=['negative.cp','negative.rc','equiv.txt','fast.cp','fast.rc','no.rc','unified.cp','unified.rc']
for variant in ('control','fast','unified','quick-control','quick-unified'):
 names.append(variant+'.timer')
 for k in ((63,) if variant.startswith('quick') else (63,62)):
  for rate in (144,29):names.append(f'{variant}-{k}-{rate}.log')
with zipfile.ZipFile(out/'observations.zip','w') as z:
 for n in names:
  data=(lab/n).read_bytes()
  assert data and b'/Users/' not in data and b'Traceback' not in data
  z.writestr(zipfile.ZipInfo(n),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
