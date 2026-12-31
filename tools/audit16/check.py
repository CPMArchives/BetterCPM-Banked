"""Validate maps and command traces, including the two focused replays."""
import csv,json,sys
from pathlib import Path
from collections import defaultdict
base=Path(sys.argv[1])
maps=json.loads((base/'maps.json').read_text())
assert len(maps)==8 and sum(len(v['images']) for v in maps.values())==20
rows=[]
for src in ('cpmsim','romwbw','focus'):
 rc=src!='cpmsim'
 runs=defaultdict(list)
 for line in (base/(src+'.jsonl')).read_text().splitlines():
  key,cmd,reply,events=json.loads(line)
  assert key in maps and ('romwbw' in key)==rc
  metric,=[e.split()[1:] for e in events if e.startswith('M ')]
  data=list(map(int,[v for v in metric if v!='D']))
  assert len(data)==(17 if rc else 14)
  rx,tx,n,m,loop,edit,host,hv,pv,cycles,total,edges=data[:12]
  assert cycles<=total and loop<96 and edit<80 and host<176
  gap=''
  if rc:
   g,=[e for e in events if e.startswith('G ')]
   gap=int(g.split()[1])
  if src=='focus':
   for event in events:
    if event.startswith('L '):
     fields=list(map(int,event.split()[5:]))
     assert len(fields)==19 and sum(fields[1:])==fields[0]
     if fields[0]==gap and cmd in ('big','dir /ver'):
      print(key,cmd,gap,fields[-2],round(fields[-2]*100/gap,2))
  run=runs[key]
  run.append((cmd,reply,cycles,total,edges,gap,hv,pv))
  if cmd=='var a=One':
   assert (rx,tx,n,m)==(885,522,10,4)
   assert (hv-run[-2][-2],pv-run[-2][-1])==(1,2)
  rows.append([src,key,len(run),cmd,reply,rx,tx,n,m,loop,edit,host,hv,pv,cycles,total,edges,gap])
 assert len(runs)==(2 if src=='focus' else 4)
 for key,r in runs.items():
  assert len(r)==19 and [r[i][1] for i in (1,3,5,16,17,18)]==['latency','One','Two','done','+','-']
  assert r[9][1]==('62 KiB COM passed' if key.endswith('62') else 'FD00h verified. BDOS and BIOS returned.')
  for a,b in ((7,8),(10,11)):
   assert r[a][1]==r[b][1] and 'Resident RCP' in r[a][1]
   assert r[a][2]==r[b][2] and r[a][3]>20*r[b][3]
  v=maps[key]; assert v['rsx']['slots']==7
  assert v['mms_code_bytes']==(0 if key.startswith('plain') or key.endswith('62') else 506 if rc else 512)
  assert sum(z-a for a,z in v['b0_patterns'])==197
  print(key,r[7][3],r[8][3],r[10][3],r[11][3])
with (base/'measurements.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('run profile step command first_reply read_bytes write_bytes read_calls write_calls loop_peak editor_peak host_sample_peak host_ready_cumulative private_ready_cumulative helper_T dispatch_T map_changes overlapping_gap_T'.split())
 w.writerows(rows)
print(len(rows),'samples checked')
