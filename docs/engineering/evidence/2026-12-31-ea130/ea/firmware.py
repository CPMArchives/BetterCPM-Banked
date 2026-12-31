from pathlib import Path as P
for name in ('control','c3'):
 for run in ['load','long','continual','full']:
  f=P('checkirq',name+'.'+run)
  raw=P(str(f)+'.raw').read_bytes()
  a=P(str(f)+'.ticks').read_text()
  ack=sum(x.startswith('ACK ') for x in a.splitlines())
  assert ack==raw.count(b'+++ BAD INT')
  print(f,ack,raw.count(b'+++ BAD INT'),len(raw),'bytes')
  if run=='full':
   ref=P('timing',name+'.load').read_text()
   assert ref==P(str(f)+'.log').read_text()
  if run in ('long','continual'):
   lines=a.splitlines()
   for i,row in enumerate(lines):
    if row.startswith('ACK '):assert lines[i+1].startswith('ENTRY ')
    if row.startswith('ENTRY '):
     x=row.split()
     assert x[4:]==['40ff60cd','0038','1'] and int(x[1],16)%256!=54 and not 0x2e00<=int(x[3],16)<=0x2eb0
 lines=P('timing',name+'.passive').read_text().splitlines()
 assert lines[-1]=='RECOVERED'
 for i,period in enumerate([73720,14744]):
  obs=[x.split() for x in lines if x.startswith('OP '+str(i)+' ')]
  tot=next(x for x in lines if x.startswith('TOTAL '+str(period)+' '))
  print(tot)
  ticks,done,lost,peak=map(int,tot.split()[1:])
  assert (done+lost)*ticks==150978560 and done==len(obs) and peak==max(int(x[3]) for x in obs)
