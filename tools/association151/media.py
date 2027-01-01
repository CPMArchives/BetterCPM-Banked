from pathlib import Path
import sys,zipfile,hashlib
if not __debug__:raise SystemExit('Enable Python assertions')
root=Path(sys.argv[1])
for line in (root/'SHA256SUMS').read_text().splitlines():
 digest,name=line.split()
 if not name.endswith(('-cpmsim.zip','-Standalone.zip','-Standalone-MMS.zip')):continue
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
 cp='cpmsim' in name
 with zipfile.ZipFile(root/name) as z:
  for path in z.namelist():
   if path.endswith('/drivea.dsk'):
    key='factory-'+path.split('/')[-2]
   elif path.endswith('/Banked-Boot.img'):
    key='factory-'+('mms' if 'MMS' in name else '63')
   elif path.endswith('/complete.img') and 'MMS' not in name:
    key=path.split('/')[-2]
   else:continue
   dest=root/key/('cpmsim' if cp else 'romwbw')
   dest.mkdir(parents=True,exist_ok=True)
   with z.open(path) as f:data=f.read(8519680)
   assert len(data)==8519680
   (dest/'drivers.img').write_bytes(data)
