"""From tools/studies, run once per layout with four test prefixes."""
import sys,re
from pathlib import Path as P
from hashlib import sha256
assert __debug__
variant,full,probe,sweep,irq=sys.argv[1:]
n={'fallback':1,'maximum':2,'preserved':2}[variant]
extra=8 if variant=='preserved' else 0
print('Layout',variant)
for v in ('cp','rc'):
 cp=v=='cp'
 def path(run):return P(f'integrate-{run}-{v}-single-fit')/v
 def get(run,ext):return (path(run)/f'boot-study-{v}63.{ext}').read_bytes()
 def trace(run):return [line.split() for line in get(run,'trace').decode().splitlines()]
 for run in [full,probe,sweep,irq]:
  for file in ['resident.mac','overlay.mac','fdf.bin','load.mac','dispatch.mac','prefix.mac','size.py','core.mac']:
   assert (path(run)/file).read_bytes()==(path(full)/file).read_bytes()
  if run!=full:
   log=get(run,'log')
   assert log.count(b'BUFFER PASS')==2 and b'BUFFER FAIL' not in log and b'PASS 64512 through FCFFh' in log
 assert [int(row[0]) for row in trace(sweep) if row[0] in ('217','218')]==[217]*257+[218]
 print(v,'257 placements, adjacent bytes and overlap checks PASS')
 listing=get(full,'resident.lst').decode()
 def label(k):return int(re.search(r'^([a-f0-9]{4}) .* '+k+':',listing,re.M)[1],16)
 end=label('TEMPLATE')+(106 if cp else 98)
 limit=(0x13b8 if cp else 0x1400)+n*256
 assert end==(0x13a1 if cp else 0x13ce)+extra and label('DISPATCH')==0x4a3
 if extra:
  assert label('SCALARS')==label('STAGE')+100 and label('MASKS')%256<=248
 if cp:
  assert f'JP 0{limit:04X}H' in (path(full)/'overlay.mac').read_text()
 print('service space %04X-%04X, %d bytes, gain %d'%(end,limit-1,limit-end,limit-end-(0 if cp else 27)))
 for run in [full,sweep]:
  rows=trace(run)
  start,stop,hits,tail,checks,*other=map(int,rows[-1][6:])
  assert (start,stop)==(end,limit) and checks>0 and hits==0
  assert (tail>0)==(n==2)
  if extra:assert other==[0]
  print(run,'monitored accesses',checks,'gap hits',hits,'1F00h scratch hits',tail,'1EE0h hits',other or 'unmeasured')
 data=get(irq,'events')
 phases=[];batch=[];lags=[];masks=[]
 for line in data.decode().splitlines():
  kind,key,t,*vals=line.split()
  if kind=='ack':
   lag=int(vals[0])
   assert int(t)==8192*(len(batch)+1)+lag and 0<=lag<8192
   batch.append(key);lags.append(lag)
  else:
   assert kind=='end' and batch==[key]*32 and vals[0]=='0'
   phases.append(int(key));batch=[];masks.append(int(vals[1]))
 assert phases==[212,214]*7+[207,209]*2 and not batch
 print(len(lags),'IRQ acknowledgments, maximum delay',max(lags),'maximum sampled mask',max(masks))
 old=P('mmspacket/results.txt').read_text().split(v+' 257 packet placements')[1].split(v+' 576 timer')[0]
 timings=[int(i) for line in old.splitlines() if line.startswith(('4096 ','57088 ','19712 ')) for i in line.split()[3::2]]
 measured=[int(t) for key,t,*_ in trace(probe) if key in ('213','215','208','210')]
 assert len(measured)==18 and measured==timings
 print('All 18 READ/WRITE times equal to packet baseline')
 before=[3618406,7164716,1422761] if cp else [3089081,6574178,1272211]
 after=[int(t) for key,t,*_ in trace(full) if key in ('243','245','247')]
 assert len(after)==6 and after[:3]==after[3:]
 for key,b,a in zip([243,245,247],before,after):
  print('FREEALL',key,'packet baseline',b,'current',a,'change %.3f%%'%(100*(a/b-1)))
 print('Bank 0 listing',sha256(get(full,'lst')).hexdigest())
sys.argv=[sys.argv[0],full,probe]
s=P('mmsbuffers/report.py').read_text().replace('0x3b0','0x39c').replace("addr('ENDMOVE')-944","addr('ENDMOVE')-924+(26 if v=='cp' else 14)")
s=s.replace('gap=(0x13b8','gap='+str(256*n)+'+(0x13b8')
exec(compile(s,'mmsbuffers/report.py','exec'))
