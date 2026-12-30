"""Short boot controls. Truncation only, no replacement firmware."""
from pathlib import Path
from test_romwbw_system import Terminal
import tempfile,os,shutil
base=Path.cwd()
for tag in ('62','63','mms','128K','256K','496K'):
 rc=tag.endswith('K')
 with tempfile.TemporaryDirectory() as tmp:
  w=Path(tmp)
  if rc:
   os.environ['PAGES']=str(32+int(tag[:-1])//16)
   shutil.copy(base/'rc-MMS.ide',w/'test.ide')
   args=[str(base/'bin/short'),'-b','-a','-f','-r',str(base/'rom'),'-i','test.ide']
   pattern='missing page 63 read'
  else:
   (w/'disks/images').mkdir(parents=True)
   data=bytearray((Path(os.environ['CP'])/tag/'drivea.dsk').read_bytes())
   assert data[18]==12
   data[12]=11
   (w/'disks/drivea.dsk').write_bytes(data)
   args=[str(base/'bin/linear')]
   pattern='INT disabled and HALT'
  t=Terminal(Path(args[0]),w,command=args)
  try:t.expect(pattern,10)
  finally:
   t.close();(base/'logs'/('below'+tag+'.log')).write_bytes(t.data)
  print(tag,pattern)
