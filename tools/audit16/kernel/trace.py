"""Check private PC sets. Intervals have exclusive upper bounds."""
import csv,json,sys,zipfile
from pathlib import Path
if not __debug__:raise SystemExit('Assertions required')
work,dest=map(Path,sys.argv[1:])
maps=json.loads(Path('docs/engineering/evidence/ccp16-audit/maps.json').read_text())
seen=set()
def expand(spans):
 points=set()
 for first,end in spans:
  assert 0<=first<end<=32768
  points.update(range(first,end))
 return points
with (dest/'calls.csv').open('w',newline='') as out:
 writer=csv.writer(out,lineterminator='\n')
 writer.writerow('profile call b0_distinct b2_distinct ccp_distinct at_1000 at_1350 at_4000 at_6000 at_4260 at_4C0C at_4C18'.split())
 for machine in ('cpmsim','romwbw'):
  for line in (work/(machine+'.jsonl')).read_text().splitlines():
   item=json.loads(line)
   name=item['profile']
   assert machine in name and name not in seen and maps[name]['images']['drivers.img']==item['image']
   seen.add(name)
   assert list(item['trace'])=='version print line dma open read close bios-status drive user'.split()
   for call,(os,services) in item['trace'].items():
    host,bank=expand(os),expand(services)
    ccp=sum(0x1e00<=p<0x4000 for p in host)+sum(0x3200<=p<0x5200 for p in bank)
    hits=[int(p in host) for p in (0x1000,0x1350,0x4000,0x6000,0x4260,0x4c0c,0x4c18)]
    assert not ccp and not bank and hits==[1,1,1,call!='bios-status',call=='bios-status',call=='print',call=='line'],(name,call,hits)
    writer.writerow([name,call,len(host),len(bank),ccp,*hits])
assert seen==maps.keys()
with zipfile.ZipFile(dest/'evidence.zip','w') as z:
 for name in ('inventory.csv','regions.csv','media.csv','cpmsim.jsonl','romwbw.jsonl'):
  z.writestr(zipfile.ZipInfo(name),(work/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print('Verified',len(seen)*10,'call intervals')
