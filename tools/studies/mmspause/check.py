from pathlib import Path
import sys
assert __debug__
for v in ['cp','rc']:
 f=Path(f'pause-{v}-single-{sys.argv[1]}/{v}/boot-study-{v}63.events')
 lines=iter([s.split() for s in f.read_text().splitlines()])
 for cycle in range(2):
  for i in range(6):
   assert next(lines)==[str(180+i),'0']
   rows=[]
   for tag,t in lines:
    if tag=='187':break
    rows.append((tag,int(t)))
   assert tag=='187'
   def times(k):return [n for a,n in rows if a==k]
   end,=times('186')
   rx=[(chr(int(a)),n) for a,n in rows if a.isdigit() and 65<=int(a)<=80]
   sent=times('send')
   ticks=times('tick')
   irq=times('188')
   lost=v=='rc' and i in (3,5)
   print(v,cycle,i,end,round(end/7372,3),''.join(a for a,n in rx),len(times('189')),len(ticks),len(irq),len(times('190')),rx[0][1]-sent[0],irq[0]-ticks[0])
   assert len(sent)==(16 if i%2 else 1)
   assert all(0<=t-40000-640*j<100 for j,t in enumerate(sent,1))
   assert ''.join(a for a,n in rx)==('P' if lost else 'ABCDEFGHIJKLMNOP'[:len(sent)])
   assert len(times('189'))==int(lost)
   assert len(ticks)==end//73720 and all(0<=t-73720*j<320 for j,t in enumerate(ticks,1))
   assert len(irq)==(1 if i>=2 else len(ticks))
   assert all((t>end)==(i>=2) for t in irq+[n for a,n in rx])
   if i<2:assert all(0<=b-a<640 for a,b in zip(ticks,irq))
   if v=='cp':assert len(times(str((list(range(97,103))+[26]+list(range(97,102)))[cycle*6+i])))==1
 assert not list(lines)
