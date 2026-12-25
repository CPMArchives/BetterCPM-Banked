from pathlib import Path as P
assert __debug__
print('profile variant cycle marker T sent BDOS_returned overflow ticks ack')
for v,name in [('cp','a'),('rc','short3'),('cp','tick'),('rc','long3'),('cp','limit'),('rc','limit3'),('cp','exit'),('rc','exit3')]:
 x=P(f'io-{v}-single-{name}/{v}/boot-study-{v}63')
 auto=name.startswith('exit')
 trace=iter(s.split() for s in x.with_suffix('.events').read_text().splitlines())
 for cycle in range(2):
  for i in range(180,186):
   assert next(trace)==[str(i),'0']
   rows=[]
   for a,t in trace:
    if a=='187':break
    rows.append((a,int(t)))
   assert a=='187'
   def times(k):return [t for a,t in rows if a==k]
   end,=times('186')
   n=1 if i%2==0 else 16 if i==181 or name in ('a','short3') else 4 if auto else 129 if name.startswith('limit') else 128
   target=b'BIG\r' if auto and i==185 else (b'ABCDEFGHIJKLMNOP'*9)[:n]
   got=bytes(int(a) for a,t in rows if a.isdigit() and 65<=int(a)<=80 and t>end)
   assert all(a.isdigit() and 65<=int(a)<=80 for a,t in rows if t>end and not a.startswith(("pages","rx")))
   cap=min(128,n) if v=='rc' else n
   tick=times('tick')
   print(v,name,cycle,i,end,len(times('send')),len(got),len(times('193')),len(tick),len(times('188')))
   assert len(times('send'))==n and max(times('send'))<end
   assert got==(b'' if auto and i==185 else target[:cap])
   assert len(times('193'))==n-cap and not times('189') and not times('192')
   if v=='rc':
    assert bytes(int(a[2:]) for a,t in rows if a.startswith('rx') and not t)==target
   assert len(tick)==len(times('188'))==(0 if name in ('short3','a') else end//73720)
   assert all(t<=u<end for t,u in zip(tick,times('188')))
 assert not list(trace)
 log=x.with_suffix('.log').read_bytes()
 assert log.count(b'PASS 64512 through FCFFh')==(6 if auto else 4)
 assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
