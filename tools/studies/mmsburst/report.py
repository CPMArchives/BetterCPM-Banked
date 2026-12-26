"""Compare the integrated run, payload probe and synthetic IM 2 run."""
import sys
from pathlib import Path
from subprocess import check_output
from hashlib import sha256
assert __debug__
full,probe,irq=sys.argv[1:]
report=check_output([sys.executable,'mmsbuffers/report.py',full,probe],text=True)
print(report.replace('prefix ','prefix before 14-byte installer '))
for v in ('cp','rc'):
 def read(run,file):
  return (Path(f'integrate-{run}-{v}-single-fit')/v/file).read_bytes()
 for file in ['resident.mac','overlay.mac','fdf.bin','load.mac','dispatch.mac','prefix.mac','size.py']:
  assert read(full,file)==read(irq,file)
 base=f'boot-study-{v}63.'
 log=read(irq,base+'log')
 assert log.count(b'BUFFER PASS')==2 and b'BUFFER FAIL' not in log and b'PASS 64512 through FCFFh' in log
 data=read(irq,base+'events')
 print(v,'IRQ events sha256',sha256(data).hexdigest())
 ids=[];lags=[];masks=[];batch=[]
 for line in data.decode().splitlines():
  kind,key,t,*vals=line.split()
  if kind=='ack':
   lag=int(vals[0])
   assert int(t)==8192*(len(batch)+1)+lag and 0<=lag<8192
   batch.append(key)
   lags.append(lag)
  else:
   assert kind=='end' and batch==[key]*32 and vals[0]=='0'
   ids.append(int(key));batch=[]
   masks.append(int(vals[1]))
 assert ids==[212,214]*7+[207,209]*2 and not batch
 print(v,len(lags),'acknowledged, max delay',max(lags),'max sampled masked span',max(masks))
 print('paired 4 KiB at 3FFFh, prior and staged T-states')
 def times(s):
  return list(map(int,[row for row in s.splitlines() if row.startswith('3FFF ')][0].split()[1:]))
 i=0 if v=='cp' else 1
 for op,a,b in zip(['WRITE','READ'],times(Path('mmsbuffers/results.txt').read_text().split('cp 64512 unique bytes per direction')[i]),times(report.split('cp 64512 unique bytes per direction')[i])):
  assert b<a
  print(op,a,b,round(100*(1-b/a),2),'percent less time')
