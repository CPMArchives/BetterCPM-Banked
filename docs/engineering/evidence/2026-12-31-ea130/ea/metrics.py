import ast,re,sys,json
from pathlib import Path
def read(n,k):return Path('timing',n+'.'+k).read_text()
def parsed(n,k):
 out=[]
 for l in read(n,k).splitlines():
  cmd,x=l.split(' [',1);q,reply=x.split('] ',1)
  r={a.split()[0]:a.split()[1:] for a in ast.literal_eval('['+q+']')}
  assert 'OVERLAP' not in r and all(int(r['D'][i])==0 for i in [2,4,5]) and r['D'][10]==r['D'][11]
  out.append((cmd,reply,int(r['D'][0]),int(r['G'][0]),int(r['D'][-1])))
 return out
for k in ['windows','table']:
 a=parsed('control',k);b=parsed('c3',k)
 assert len(a)==len(b)==(17 if k=='windows' else 51)
 assert all(i[:2]==j[:2] for i,j in zip(a,b))
 print(k,'dispatch gap regressions',[(i[0],i[3],j[3]) for i,j in zip(a,b) if i[3]<j[3]])
 for name,v in [('control',a),('c3',b)]+([('old',parsed('old',k))] if k=='windows' else []):
  print(name,'max in gap',max(x[3] for x in v),'max outside between commands',max(x[4] for x in v[1:]))
  if k=='windows':print('short and long',v[2][2:4],v[6][2:4])
for k in sys.argv[1:]:
 for n in ['control','c3']:
  groups={}
  cases=read(n,k).split('RECOVERED\n')
  assert cases.pop()=='' and len(cases)==dict(load=12,stress=16,dense=8,long=4,continual=1,flow=4)[k]
  for case in cases:
   rows=[r.split() for r in case.strip().splitlines()];mode,period,phase=map(int,rows[0][1:])
   count=dict(load=16,stress=32,dense=32,long=256,continual=2048,flow=32)[k]
   req=[x for x in rows if x[0]=='REQ'];assert [int(x[1]) for x in req]==list(range(count))
   assert all(0<=int(x[2])-phase-i*period<36 for i,x in enumerate(req))
   done,lost,left,peak=map(int,next(x[1:] for x in rows if x[0]=='END'))
   ack=[x for x in rows if x[0]==('ACK' if mode else 'READ')]
   assert done==len(ack) and done+lost==count and not left and peak==max(int(x[-1]) for x in ack)
   if not mode and k!='flow':assert rows[-1]==['EDITOR',''.join(x[1] for x in ack)]
   if k=='flow':
    data=b'rem 123\rrem 456\rrem 789\rrem 000\r'
    last_index=-1
    for row in rows:
     if row[0]=='REQ':last_index=int(row[1])
     if row[0]=='READ':assert int(row[1],16)==data[last_index]
   if k!='load':
    for i,x in enumerate(rows):
     if x[0]=='ACK':assert rows[i+1][0]=='ENTRY'
     if x[0]=='ENTRY':assert x[4:]==['40ff60cd','0038','1'] and int(x[1],16)%256!=54 and not 0x2e00<=int(x[3],16)<=0x2eb0,x
   g=groups.setdefault(period,[0,0,0,0]);g[0]+=done;g[1]+=lost;g[2]=max(peak,g[2]);g[3]+=sum(x[0]=='ENTRY' for x in rows)
  print(k,n,groups)
