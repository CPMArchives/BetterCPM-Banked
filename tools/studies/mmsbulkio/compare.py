"""Check equivalent clients and guard-object runs. Run from tools/studies."""
from pathlib import Path as P
import hashlib,os
from fragmentcases import script
assert __debug__
variants=['base','fast','cache']
main=['w3','bu0','bu4']
for v,prefix in [('cp','fg'),('rc','fh')]:
 for irq in ['off','irq']:
  roots=[P(f'integrate-{tag}{v}{irq}-{v}-single-fit')/v for tag in main]
  for f in ['wide.bin','chain.bin','mix.mac','wrap.bin']:
   assert len({(d/f).read_bytes() for d in roots})==1
  print(v,irq,'clients identical')
  def ends(root):
   return [tuple(map(int,l.split()[1:])) for l in (root/'events').read_text().splitlines() if l.startswith('end ')]
  runs=[ends(d) for d in roots]
  for name,i in [('FILL 1 MiB',21),('COPY 1 MiB',26),('FILL 17',4),('COPY right 131073',5),('COPY left 131073',6),('COPY right 65536 aligned',7)]:
   costs=[r[i][1] for r in runs]
   print(name,*costs,'time reduction vs base %',*[round(100*(1-x/costs[0]),2) for x in costs[1:]])
 guard=[]
 for var in variants:
  d=P(f'integrate-{prefix}{var}{v}irq-{v}-single-fit')/v
  b=d/f'boot-study-{v}63'
  assert (d/'wide.mac').read_text().split('TABLE:\n')[1].split('        END')[0].strip()==script().strip()
  guard.append((d/'wide.bin').read_bytes())
  log=b.with_suffix('.log').read_bytes()
  assert b'MMS WIDE PASS' in log and b'FAIL' not in log
  trace=b.with_suffix('.trace').read_text().splitlines()
  last=max(i for i,l in enumerate(trace) if l.startswith('202 '))
  hops=sum(l.startswith('206 ') for l in trace[last+1:])
  assert hops>0
  events=(d/'events').read_text().splitlines()
  assert len(ends(d))==22 and all(not x[2] for x in ends(d))
  delays=[int(l.split()[-1]) for l in events if l.startswith('ack ')]
  assert max(delays)<8192
  print(v,var,'guard 384 passed, fragmented readback 700000, link traversals',hops,'max ack delay',max(delays),'log',hashlib.sha256(log).hexdigest())
 assert len(set(guard))==1
print('PASS')
