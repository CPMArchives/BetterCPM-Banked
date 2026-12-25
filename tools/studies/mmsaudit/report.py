"""Validate trace intervals. Run with assertions enabled."""
from pathlib import Path
import hashlib
assert __debug__
print('# System bank observations and MMS timings')
for mode in ['cp63','rc63']:
 tag='boot-study-'+mode
 log=Path(tag+'.log').read_bytes()
 lines=Path(mode+'.txt').read_text().splitlines()
 assert lines[-1]=='PASS '+tag and lines[2]=='size '+('512' if mode=='cp63' else '504')
 assert log.count(b'MMS PASS')==4 and b'MMS FAIL' not in log
 for marker in [b'PASS 64512',b'TPA 64512',b'Checks passed',b'Erase?',b'Drive assignments saved',b'Z80HDB USB test disk',b'mounted read/write']:
  assert marker in log,marker
 assert log.count(b'PROBE    COM')>=2
 trace=Path(tag+'.trace').read_text().splitlines()
 rows=[tuple(map(int,line.split()[:4])) for line in trace]
 print('\n## '+mode+'\n')
 print('Intervals ending at kernel entry or probe boundary. The boot row includes firmware.\n')
 print('| Interval | Reads | Writes | Lowest | Highest |\n|---|---:|---:|---|---|')
 starts=[i for i,r in enumerate(rows) if r[0]==201]
 assert len(starts)==4
 assert rows[0][0]==204 and starts[0]==1
 for index,label in [(0,'Boot to first INIT'),(1,'INIT to first probe'),(starts[1],'Live table during storage workload'),(starts[3],'Warm return after second fill')]:
  _,_,r,w=rows[index]
  if index or mode=='cp63':assert r==w==0
  else:assert r*w>0
  low,high=trace[index].split()[-2:] if r+w else ('—','—')
  print(f'| {label} | {r} | {w} | {low} | {high} |')
 recovery=rows[starts[1]+2:starts[2]+1]
 assert [x[0] for x in recovery]==[204,204,201] and all(x[2:]==(0,0) for x in recovery)
 print('| COLD through Verify and Boot to probe | 0 | 0 | — | — |')
 for i in (starts[1],starts[3]):assert rows[i+1][2:]==(3584,0)
 def samples(i):
  result=[]
  for n in (1,8,32,128,256,512):
   block=rows[i+1:i+24]
   assert block[1][1]==block[2][1]==11 and block[4][1]-11==2683
   assert block[6][2:]==block[14][2:]==(7*n,0)
   result.append([n]+[block[j][1]-11 for j in range(6,23,2)])
   i+=23
  assert rows[i+1][0]==202
  return result
 a=samples(starts[0])
 assert a==samples(starts[2])
 print('\nT-states including CALL and RET. Both sweeps agree. Append and front restore a deleted record.\n')
 print('| Records | Count | Write first | Read first | Write last | Read last | Free last | Append | Free first | Insert first |')
 print('|'+'---:|'*10)
 for values in a:print('| '+' | '.join(map(str,values))+' |')
 print('\n| Alternating holes | T-states | Estimated ms at 7.372 MHz |\n|---|---:|---:|')
 for name,i in zip(['Allocate 256 units','Read ordinal 255','Release','Fail 257 and roll back'],[-8,-6,-4,-2]):
  t=rows[i][1]-11
  print(f'| {name} | {t} | {t/7372:.2f} |')
 print('\n~~~\n'+lines[0]+'\nConsole SHA-256 '+hashlib.sha256(log).hexdigest()+'\n~~~')
