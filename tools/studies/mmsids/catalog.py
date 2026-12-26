"""Count ID patterns independently of whether the volume driver admits a format."""
from collections import Counter
from pathlib import Path
from os import environ
from fdf_v1 import read_fdb

lab=Path(environ['LAB'])
for path,base in [(next(lab.glob('*/factory/63/drivea.dsk')),0x20000),
                  (lab/'Banked-USB.ide',0x20400)]:
 a=path.read_bytes()
 i=next(j for j in range(base,base+16384,32) if a[j:j+12]==b'\0DISK    FDB')
 blocks=[int.from_bytes(a[j:j+2],'little') for j in range(i+16,i+32,2)]
 data=b''.join(a[base+4096*n:base+4096*(n+1)] for n in blocks if n)
 db=read_fdb(data[:a[i+15]*128])
 counts=Counter()
 for entry in db.descriptors:
  f=entry.format
  if not f or not f.sector_ids:
   counts['no decoded ID list']+=1
   continue
  ids=sorted(f.sector_ids)
  if ids==list(range(ids[0],ids[0]+len(ids))):
   counts['base '+str(ids[0])]+=1
  else:
   counts['gapped']+=1
   print('gapped',entry.ident,ids)
 print(path.name,len(db.descriptors),dict(counts))
