"""Run in tools/studies with the candidate prefix and control prefix."""
import sys,re
from pathlib import Path
from hashlib import sha256
assert __debug__
prefix,control=sys.argv[1:]
full,probe,irq=[prefix+m for m in ('full','probe','irq')]
def run(v,mode,file):
 name=control if mode=='control' else prefix+mode
 return (Path(f'integrate-{name}-{v}-single-fit')/v/file).read_bytes()
for v in ('cp','rc'):
 base='boot-study-'+v+'63.'
 def read(mode,ext):return run(v,mode,base+ext)
 def tags(mode):return [list(map(int,row.split()[:2])) for row in read(mode,'trace').splitlines()]
 for m in ('aligned','irq','probe','sweep','short','control'):
  log=read(m,'log')
  assert log.count(b'BUFFER PASS')==2 and b'BUFFER FAIL' not in log and b'PASS 64512 through FCFFh' in log
  if m!='control':
   for f in ['resident.mac','overlay.mac','fdf.bin','load.mac','dispatch.mac','prefix.mac','size.py']:
    assert run(v,m,f)==run(v,'probe',f)
  else:
   assert sha256(run(v,m,'resident.mac')).hexdigest() in Path('mmsburst/results.txt').read_text()
 assert [i for i,t in tags('sweep') if i in (217,218)]==[217]*257+[218]
 print(v,'257 packet placements plus adjacency and overlap PASS')
 def timed(m):return [t for i,t in tags(m) if i in (213,215,208,210)]
 assert timed('aligned')==timed('probe')
 print('aligned and unaligned timings identical')
 print('bytes start control-W candidate-W control-R candidate-R')
 def compare(a,b,labels):
  assert len(a)==len(b)==2*len(labels)
  for j,label in enumerate(labels):
   i=j*2
   print(label,a[i],b[i],a[i+1],b[i+1])
   assert a[i]>=b[i] and a[i+1]>=b[i+1]
 compare(timed('control')[:12],timed('short')[:12],[f'{n} {addr}' for addr in ['3FFF','B001'] for n in [1,128,512]])
 lines=Path('mmsburst/results.txt').read_text().split(v+' resident.mac ')[1].split('PASS '+v)[0]
 rows=re.findall(r'^([0-9A-F]{4}) (\d+) (\d+)$',lines,re.M)
 prior=[int(t) for row in rows for t in row[1:]]
 for w,r in re.findall(r'bytes WRITE / READ (\d+) (\d+)',lines):prior.extend([int(w),int(r)])
 compare(prior,timed('probe'),['4096 '+r[0] for r in rows]+['57088 0100','19712 B000'])
 data=read('irq','events')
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
 print(v,len(lags),'timer acknowledgments, max delay',max(lags),'max sampled masked span',max(masks))
 print('events',sha256(data).hexdigest())
# Reuse parent integration checks with the revised prefix position.
sys.argv=[sys.argv[0],full,probe]
s=Path('mmsbuffers/report.py').read_text().replace('0x3b0','0x39c').replace("addr('ENDMOVE')-944","addr('ENDMOVE')-924+(26 if v=='cp' else 14)")
exec(compile(s,'mmsbuffers/report.py','exec'))
