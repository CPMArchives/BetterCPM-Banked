from pathlib import Path
import sys,statistics as st,collections
for n in sys.argv[1:]:
 path=Path(n)
 logs=path.with_suffix('.log').read_text()
 console=(path/'console.bin').read_bytes().upper()
 assert b'BAD INT' not in console and b'DRIVER OK' in console and b'RECOVERED' in console and logs.rstrip().endswith('PROMPT PASS')
 ex=path/'extra'
 aux={int(s[0]):s[1:] for s in map(str.split,ex.read_text().splitlines())} if ex.exists() else {}
 runs=[]; current=None; other=collections.Counter()
 for line in (path/'ctc.log').read_text().splitlines():
  k,t,*z=line.split();t=int(t)
  if k=='W':
   if z in [['3','167'],['3','199']]:
    events=[];runs.append(events);current=None;count=0
   if z==['3','3']:
    if current:current['cancel']=True
    if len(runs)>2:assert count==3
  elif k=='R':
   if events:events[-1]['due']=t
   assert int(z[0])==int(current is not None)
   events.append(dict(R=t,merged=bool(current)))
   if not current:current=events[-1]
  elif k=='D':continue
  else:
   assert current and k not in current
   current[k]=t
   if k=='I':
    assert current['P']<=t and int(z[3])==count
    current['in']=int(z[4])
   if k=='A':
    if 'I' not in current:
     if aux:other[tuple(aux[t][0:2]+aux[t][-1:])]+=1
     current=None
    elif aux:assert int(aux[t][1])==6
   if k=='C':
    assert current['I']<=current['A']<=t
    count=(count+1)%256;assert count==int(z[0]);current=None
 assert len(runs)==702
 print(n,'unpaired (IM2 wiring,last vector,live device)',dict(other))
 for id,group in zip(['144','29','CTCH'],[runs[:1],runs[1:2],runs[2:]]):
  rows=sum(group,[]);done=[e for e in rows if 'C' in e]
  merged=sum(e['merged'] for e in rows);cleared=sum('A' in e and 'I' not in e for e in rows);stopped=sum('cancel'in e for e in rows)
  assert len(rows)==len(done)+merged+cleared+stopped
  timed=[e for e in done if 'due'in e]
  split=[sum(e['C']<e['due'] for e in timed),sum(e['P']>=e['due'] for e in timed),sum(e['P']<e['due']<=e['C'] for e in timed),len(done)-len(timed)]
  assert sum(split)==len(done)
  print(id,len(rows),merged,cleared,stopped,len(done),split,'dispatch',sum(e['in'] for e in done),'first',sum('C'in e and 'due'in e and e['C']<e['due'] for e in rows[:2048]),'median/max',[(int(st.median(a)),max(a)) for a in [[e[b]-e[a] for e in done] for a,b in ['RP','PI','IC','RC']]])
