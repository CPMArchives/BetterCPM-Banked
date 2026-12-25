"""Check BOTH full cycles, including events that leave the transient via WBOOT."""
from pathlib import Path as P
import sys,re,hashlib
assert __debug__
v,variant=sys.argv[1:]
cp=v=='cp'
mix=variant=='single'
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
assert any(s.startswith('57f0' if cp else '57dc') and 'LIMIT:' in s for s in P(base+'.lst').read_text().splitlines())
lib=P(base+'.resident.lst').read_text()
def addr(name):
 return int(re.search(r'^([0-9a-f]{4}) .* '+name+':',lib,re.M)[1],16)
end=addr('TEMPLATE')+(106 if cp else 98)
assert addr('DATA0')==1024 and end<=(0x13b8 if cp else 0x1400)
print(v,variant,'end exclusive',hex(end),'free',(0x13b8 if cp else 0x1400)-end)
print('normalized resident source sha256',hashlib.sha256(P('resident.mac').read_bytes().replace(b'60427,65535',b'60438,65535')).hexdigest())
trace=P(base+'.trace').read_text().splitlines()
rows=[list(map(int,s.split()[:4])) for s in trace]
for i,(tag,t,r,w) in enumerate(rows):
 if tag==201:
  assert not w and r==(8 if rows[i-1][0]==241 else 0)
assert sum(a==204 for a,*_ in rows)==2
if not mix:
 keys=list(range(210,232))+[248,249,232,233,234,235,250,251,252,253]+list(range(236,248))
 pairs=[(a,t) for a,t,r,w in rows if a>=210]
 assert [a for a,t in pairs]==keys*2
 times=[t for a,t in pairs if a%2]
 assert times[:22]==times[22:]
 print('19 allocation boundaries twice, T-states including marker',times[:22])
else:
 keys=[203,241,205,241]+list(range(210,228))+[242,243,228,229,230,231,244,245,232,233,246,247,234,235]
 pairs=[(a,t) for a,t,r,w in rows if a not in (201,202,204)]
 assert [a for a,t in pairs]==keys*2
 times=[t for a,t in pairs if a in (241,243,245,247)]
 assert times[:5]==times[5:]
 print('two recoveries and three FREEALL intervals T-states',times[:5])
 lines=iter(s.split() for s in P(base+'.events').read_text().splitlines())
 for cycle in range(2):
  for i in range(6):
   assert next(lines)==[str(180+i),'0']
   events=[]
   for a,t in lines:
    if a=='187':break
    events.append((a,int(t)))
   assert a=='187'
   def at(k):return [n for a,n in events if a==k]
   end,=at('186')
   rx=[(chr(int(a)),n) for a,n in events if a.isdigit() and 65<=int(a)<=80]
   ticks=at('tick')
   irq=at('188')
   assert len(at('send'))==(16 if i%2 else 1)
   assert ''.join(a for a,n in rx)=='ABCDEFGHIJKLMNOP'[:len(at('send'))]
   assert not at('189') and not at('192')
   assert len(ticks)==end//73720==len(irq)
   assert all(0<=b-a<73720 for a,b in zip(ticks,irq))
   assert all(t<end for t in irq+[n for a,n in rx])
   assert len(at('191'))==(len(irq)+len(at('190')) if i>=2 else 0)
   print('cycle trial T rx ticks rejected',cycle,i,end,len(rx),len(irq),len(at('191')))
 assert not list(lines)
print('PASS',v,variant)
