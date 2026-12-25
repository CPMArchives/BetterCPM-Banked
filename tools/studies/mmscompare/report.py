from pathlib import Path
from hashlib import sha256
assert __debug__
print('# Private MMS call comparison\n\nAll timing columns use T-states including CALL and RET. Resident bytes include the seven RC scratch bytes.\n')
def check(v,m,case,passes):
 d=Path(v)
 tag=f'boot-{case}-{m}'
 log=(d/(tag+'.log')).read_bytes()
 summary=(d/((m if case=='study' else tag)+'.txt')).read_text().splitlines()
 assert summary[-1]=='PASS '+tag and log.count(b'MMS PASS')==passes and b'MMS FAIL' not in log
 if passes>1:assert log.count(b'PASS 64512')==(2 if passes==6 else 1)
 size=int(summary[2].split()[1])+(7 if m=='rc63' else 0)
 assert size<=512
 return size,sha256(log).hexdigest()
for m in ('cp63','rc63'):
 print('## '+m+'\n')
 print('| Build | Resident | Allocate 256 | Read ordinal 255 | Free | Request 257 | Outcome |')
 print('|'+'---|'*7)
 times=[]
 for v in ('control','first','cache','both'):
  size,_=check(v,m,'study',2)
  rows=[list(map(int,x.split()[:4])) for x in Path(v,'boot-study-'+m+'.trace').read_text().splitlines()]
  assert rows[1][0]==201 and rows[141][2:]==[0,0] and rows[142][2:]==[3584,0]
  for i,n in enumerate([1,8,32,128,256,512]):
   block=rows[2+i*23:25+i*23]
   assert block[1][1]==block[2][1]==11 and block[4][1]==2694 and block[6][2]==n*7
   times.append([v,n]+[block[j][1]-11 for j in range(6,23,2)])
  print('|',v,'|',size,'|',*[str(rows[j][1]-11)+' |' for j in (-8,-6,-4,-2)],'success' if v in ('first','both') else 'rollback','|')
 print('\n| Build | Rows | Count | Write first | Read first | Write last | Read last | Free last | Append | Free first | Insert first |')
 print('|'+'---|'*11)
 for row in times:print('| '+' | '.join(map(str,row))+' |')
 print('\n### Guest validation and terminal SHA-256\n')
 print('~~~')
 for v,c in [('shift','study'),('first','eight'),('cache','eight'),('both','eight'),('both','single')]:
  print(v,c,*check(v,m,c,1 if v=='shift' else 6))
 print('~~~')
 if m=='cp63':print()
