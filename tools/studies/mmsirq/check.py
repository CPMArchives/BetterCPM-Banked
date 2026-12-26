from pathlib import Path
import sys
assert __debug__
print('platform run cycle trial duration_T rx max_rx_delay_T ticks max_ack_delay_T refused min_SP maps')
for v,base in zip(['cp','rc'],sys.argv[1:3]):
 for variant in (base,'stress'):
  stress=variant=='stress'
  f=Path(f'irq-{v}-single-{variant}/{v}/boot-study-{v}63.events')
  lines=iter(s.split() for s in f.read_text().splitlines())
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
    rejected=times('191')
    maps=[(a,n) for a,n in rows if a.startswith('map')]
    print(v,variant,cycle,i,end,len(rx),max(b-a for a,(_,b) in zip(sent,rx)),len(ticks),max(b-a for a,b in zip(ticks,irq)),len(rejected),hex(min((n for a,n in maps),default=0)),','.join(sorted(set(a for a,n in maps))) or '-')
    assert len(sent)==((128 if stress and i>1 else 16) if i%2 else 1)
    assert ''.join(a for a,n in rx)==('ABCDEFGHIJKLMNOP'*8)[:len(sent)]
    assert not times('189') and not times('192')
    assert len(ticks)==end//73720==len(irq)
    assert all(0<=b-a<73720 for a,b in zip(ticks,irq))
    assert all(t<end for t in irq+[n for a,n in rx])
    assert len(rejected)==(len(irq)+len(times('190')) if i>=2 else 0)
    if stress and i>=2:
     assert len(maps)==len(rejected) and all(0xAF00<=n<0xB000 for a,n in maps)
    if v=='cp':assert len(times(str((list(range(97,103))+[26]+list(range(97,102)))[cycle*6+i])))==1
  assert not list(lines)
