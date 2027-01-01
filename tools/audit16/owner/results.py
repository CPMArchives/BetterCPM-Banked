"""Require complete matched replays. Report changes including unfavorable timings."""
from pathlib import Path
import csv,json,sys
if not __debug__: raise SystemExit('assertions required')
lab,dest=map(Path,sys.argv[1:])
def load(path):
 return [json.loads(line) for line in path.read_text().splitlines()]
def measures(events,rc):
 m,=[line.split() for line in events if line.startswith('M ')]
 data=[int(x) for x in m[1:] if x!='D']
 gaps=[int(line.split()[1]) for line in events if line.startswith('G ')]
 assert len(gaps)==int(rc)
 return (sum(data[:2]),data[10],data[11],gaps[0] if rc else '',*data[4:7])
with dest.open('w',newline='') as f:
 out=csv.writer(f,lineterminator='\n')
 columns='transfer_bytes dispatch_T mappings gap_T dispatch_peak editor_peak host_sample'.split()
 out.writerow(['set','profile','step','command','first_reply']+[k+'_'+c for k in ('release','trial') for c in columns])
 for code,platform in [('cp','cpmsim'),('rc','romwbw')]:
  for case,source,n in [('trial',Path('docs/engineering/evidence/ccp16-audit')/(platform+'.jsonl'),76),('full',lab/('control.'+code),60)]:
   a,b=load(source),load(lab/(case+'.'+code))
   assert len(a)==len(b)==n
   print(platform,case)
   for i,(r,s) in enumerate(zip(a,b)):
    assert r[:3]==s[:3],(i,r,s)
    u,v=[measures(line[3],code=='rc') for line in (r,s)]
    out.writerow([case,*s[:1],i%19+1 if n==76 else i+1,*s[1:3],*u,*v])
    if v[0]>u[0] or v[1]>u[1] or v[3]>u[3]: print(i,s[1],u[:4],v[:4])
   assert len(set(r[0] for r in b))==(4 if n==76 else 1)
   if n==76:
    assert all(v[2].startswith(('FD00h verified','62 KiB COM passed')) for v in b[9::19])
   else:
    assert b[2][2]=='Hello MiXeD' and b[57][2]=='TOOLONGVALUE'
  assert (lab/('mutation.'+code)).read_text().endswith('PASS '+platform+'\n')
