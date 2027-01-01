"""Verify execution observations and CTC2/3 accounting. Never interpret CTC as lossless."""
from pathlib import Path
import csv,json,sys,hashlib,collections
if not __debug__: raise SystemExit('enable assertions')
lab,dest=map(Path,sys.argv[1:])
dest.mkdir(parents=True,exist_ok=True)
def timer(p,rate):
 events=p.read_text().splitlines()
 rows=[];current=None;on=False;stop=False;writes=[];last=0
 for raw in events:
  tag,stamp,*a=raw.split()
  t=int(stamp)
  assert t>=last
  last=t
  if tag=='W':
   if a==['3','199']:on=True
   if on:writes.append([int(x) for x in a])
   if a==['3','3'] and on:stop=True;break
   continue
  assert on and not stop
  if tag=='R':
   busy=int(a[0])
   assert busy==int(current is not None) and a[1]=='1'
   if rows:rows[-1]['next']=t
   rows.append(dict(R=t,busy=busy))
   if not busy:current=rows[-1]
  else:
   assert current is not None and tag in ('P','I','A','C') and tag not in current
   current[tag]=t
   if tag=='I':
    assert a[0]=='a010' and 'P' in current and a[-1]=='1'
   if tag=='C':
    assert all(k in current for k in 'RPIAC')
    current=None
 assert stop and writes==[[3,199],[3,2],[2,39],[2,rate],[3,3]]
 done=[r for r in rows if 'C' in r]
 pending=int(current is not None)
 assert len(rows)==sum(r['busy'] for r in rows)+len(done)+pending
 assert not pending or 'I' not in current
 assert len(done)>0
 start=int(events[4].split()[1])
 assert events[4].split()[2:]==['2',str(rate)]
 return dict(window=t-start,last_completion_to_stop=t-done[-1]['C'],
             max_between_completions=max(b['C']-a['C'] for a,b in zip(done,done[1:])),expiries=len(rows),coalesced=sum(r['busy'] for r in rows),completed=len(done),shutdown_pending=pending,
             timely=sum(r['C']<r.get('next',0) for r in done),unscored=sum('next' not in r for r in done),
             max_request_to_presentation=max(r['P']-r['R'] for r in done),max_presentation_to_entry=max(r['I']-r['P'] for r in done),
             max_request_to_return=max(r['C']-r['R'] for r in done),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
out={}
for trial in ('control','fast','unified','quick-control','quick-unified'):
 for k in ((63,) if trial.startswith('quick') else (63,62)):
  for rate in (144,29):
   label=f'{trial}-{k}-{rate}'
   path=lab/(label+'.log')
   assert f'{k} {rate} {len(path.read_text().splitlines())}' in (lab/(trial+'.timer')).read_text().splitlines()
   v=out[label]=timer(path,rate)
   print(label,v['expiries'],v['completed'],v['timely'],v['max_request_to_return'])
(dest/'ctc.json').write_text(json.dumps(out,indent=2)+'\n')
baseline=Path('docs/engineering/evidence/ccp16-audit')
def read(p):
 rows=collections.defaultdict(list)
 for l in p.read_text().splitlines():
  key,cmd,reply,events=json.loads(l)
  data,=[r.split()[1:] for r in events if r.startswith('M ')]
  g=[int(r.split()[1]) for r in events if r.startswith('G ')]
  x=list(map(int,[v for v in data if v!='D']))
  assert len(g)==int('romwbw' in key)
  rows[key].append([cmd,reply,x[10],x[11],g[0] if g else '',*x[4:7]])
 for key,seq in rows.items():
  assert len(seq)==19 and seq[9][1].startswith('62 KiB' if key.endswith('62') else 'FD00h')
 return rows
with (dest/'paired.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('variant profile step command reply dispatch_T mapping_changes eligible_gap_T dispatcher_peak editor_peak host_sample_peak'.split())
 for platform,code in [('cpmsim','cp'),('romwbw','rc')]:
  control=read(baseline/(platform+'.jsonl'))
  for trial in (['control','fast','unified'] if code=='cp' else ['control','no','fast','unified']):
   samples=control if trial=='control' else read(lab/(trial+'.'+code))
   assert len(samples)==(2 if trial=='no' else 4)
   for key,seq in samples.items():
    for i,r in enumerate(seq):
     assert r[:2]==control[key][i][:2]
     w.writerow([trial,key,i+1,*r])
    if trial!='control':assert seq[9][2]<control[key][9][2]
    if trial=='unified':assert seq[7][2]<control[key][7][2]
for code in ['cp','rc']:
 data=(lab/('negative.'+code)).read_text()
 assert len(data.splitlines())==12 and data.count('READ ERROR')==4 and data.count('FILE WILL NOT FIT')==2
 (dest/('negative-'+code+'.txt')).write_text(data)
(dest/'equiv.txt').write_text((lab/'equiv.txt').read_text())
