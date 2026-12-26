"""Run from tools/studies with the same N prefix as the four guest builds."""
from pathlib import Path as P
import os,re,sys,hashlib,statistics
from collections import Counter
assert __debug__
prefix=sys.argv[1]
services='ALLOC FREE READ WRITE FILL COPY QUERY RESIZE RESERVE TRANSFER INFO FREEALL MAXALLOC MAP UNMAP'.split()
phases=['bare','loaded','forward','unloaded']
measure={}
for v in ('cp','rc'):
 for choice in ('translate','direct'):
  key=v+choice
  root=P(f'integrate-{prefix}{key}-{v}-single-fit')/v
  base=root/('boot-study-'+v+'63')
  build=(P(os.environ['LOGS'])/key).read_text()
  assert 'PASS ABI '+base.name in build
  print(key)
  for line in build.splitlines():
   if line.startswith(('layouts ','size ','boot-study-','end before','ABI addresses','XSUB ','mix ','PASS ABI')): print(line)
  end=int(re.search(r'end before prep (0x\w+)',build)[1],16)
  print('service bytes added',end-(0x13a9 if v=='cp' else 0x13d6),'remaining',(0x15b8 if v=='cp' else 0x1600)-end)
  lst=base.with_suffix('.install.lst').read_text()
  addr=lambda label:int(re.search(r'^([a-f0-9]{4}) .*? '+label+':',lst,re.M)[1],16)
  assert addr('PLIMIT')-addr('PATCH')==21
  raw=base.with_suffix('.log').read_bytes()
  lines=raw.decode('latin1').replace('\r','').splitlines()
  wanted=['DISC unavailable','MMS PASS','DISC API 1.0','MMS PASS','TICK 1.0','01 counter','WRAP '+'B unaffected','MMS PASS','02 counter','MMS PASS','31 counter','PASS 64512 through FCFFh','Service unavailable','MMS PASS','PASS 64512 through FCFFh']
  assert [x for x in lines if x in wanted]==wanted
  assert b'MMS FAIL' not in raw and b'WRAP FAIL' not in raw
  print(' | '.join(wanted))
  for ext in ('log','trace'):print(ext,hashlib.sha256(base.with_suffix('.'+ext).read_bytes()).hexdigest())
  rows=[tuple(map(int,x.split()[:2])) for x in base.with_suffix('.trace').read_text().splitlines()]
  assert sum(j==208 for j,t in rows)==1
  print("33 rejected layout probes, body sentinel passed")
  expected=[10,6,192,192,15,22,15,10,10,11,29,2,6,14]
  assert 'layouts '+str(expected) in build
  changed=[]
  for i,(id,t) in enumerate(rows):
   if id==251:
    n=[j-225 for j,_ in rows[i+1:i+4]]
    assert all(0<=x<16 for x in n)
    changed.append((0xf000+n[0]*256+n[1]*16+n[2])&65535)
  print('1024-byte snapshot differences',[(hex(k),x) for k,x in Counter(changed).items()])
  assert not set(changed)-({0xfed6,0xff0b,0xff4b,0xff4c} if v=='cp' else set())
  starts=[i for i,(j,t) in enumerate(rows) if j==201]
  ends=[i for i,(j,t) in enumerate(rows) if j==202]
  assert len(starts)==len(ends)==5 and all(j!=252 for j,t in rows)
  assert sum(j==253 for j,t in rows)==8
  for phase,a,b in zip(phases,starts[1:],ends[1:]):
   assert sum(j==253 for j,t in rows[a:b])==2
   assert sum(j==254 for j,t in rows[a:b])==2
   assert sum(j==207 for j,t in rows[a:b])==46
   print(phase,"input snapshots matched 46")
   n=7
   assert f'release mode explicit probes {n}' in build
   print(phase,"mapped refusals",2*n,"inactive refusals 4")
   calls=[(j-210,rows[i+1][1]) for i,(j,t) in enumerate(rows) if a<i<b and 209<=j<=224]
   assert all(rows[i+1][0]==250 for i,(j,t) in enumerate(rows) if a<i<b and 209<=j<=224)
   assert [sum(k==j for k,t in calls) for j in range(15)]==[3,3,12,2,2,4,6,4,1,1,1,1,1,4,2]
   assert len(calls)==48 and calls[-1][0]==-1
   measure[key,phase]=calls[:-1]
   print(phase,'47 operations T',sum(t for j,t in calls[:-1]),'invalid selector T',calls[-1][1])
   print("release intervals", [t for j,t in calls if j==14])
   assert all(t>0 for j,t in calls)
   assert int(re.search(r'^size (\d+)',build,re.M)[1])==(512 if v=='cp' else 492)
   assert end <= (0x15b8 if v=='cp' else 0x1600)
  if choice=='translate':
   old=end
   src=root
  else:
   print("contiguous bytes recovered",old-end)
   for file in ['mix.mac','hi.mac','chain.bin','wrap.bin']:
    assert (root/file).read_bytes()==(src/file).read_bytes(),file
   print("paired clients identical")
 for phase in phases:
  x,y=[measure[v+key,phase] for key in ('translate','direct')]
  assert [j for j,t in x]==[j for j,t in y]
  print(v,phase,"savings",sum(a-b for (_,a),(_,b) in zip(x,y)))
  if phase=='bare':
   print("service count translated direct saved")
   for j,label in enumerate(services):
    l=[t for k,t in x if k==j]
    r=[t for k,t in y if k==j]
    print(label,len(l),sum(l),sum(r),sum(l)-sum(r))
print("PASS")
