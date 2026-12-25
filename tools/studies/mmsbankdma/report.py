from pathlib import Path
from statistics import median
assert __debug__
print('# Bank and task-image DMA results\n')
print('| Operation | Mode | Extra T/byte | Commands | Guest T | At 7.372 MHz (ms) | Host interval median (µs) |')
print('|---|---|---:|---:|---:|---:|---:|')
inputs=set()
raw=[]
base={}
for mode in ('record','bulk'):
 for rate in ('free','charged'):
  cost=6 if rate=='charged' else 0
  pairs={'bank':[], 'switch':[]}
  for i in range(1,4):
   prefix=f'{mode}-{rate}-{i}.'
   lines=Path(prefix+'txt').read_text().splitlines()
   inputs.add(lines[0])
   assert lines[-1]=='PASS boot-study-cp63' and lines[2]=='size 480'
   assert lines[3].startswith('bank 1894 overlay 79 ')
   log=Path(prefix+'log').read_bytes()
   for msg,n in [(b'SWITCH PASS',2),(b'MMS PASS',4),(b'PASS 64512 through FCFFh',3),(b'Drive assignments saved',2),(b'TPA 64512 bytes',1)]:
    assert log.count(msg)>=n,(prefix,msg)
   assert b'MMS FAIL' not in log
   def rows(ext):
    return [list(map(int,r.split()[:2 if ext=='trace' else 7])) for r in Path(prefix+ext).read_text().splitlines() if r.startswith('22')]
   t,d=rows('trace'),rows('dma')
   assert [x[0] for x in t]==[x[0] for x in d]==list(range(220,230))*2
   raw.append(prefix+lines[4])
   for (id,elapsed),(_,moves,charge,ns,errors,wall,volume) in zip(t,d):
    if id not in (222,224,226,228):continue
    raw.append(f'{id} {elapsed} {moves} {charge} {ns} {errors} {wall} {volume}')
    if id==228:
     assert errors==6 and moves==volume==0
     continue
    bank=id==222
    assert errors==0 and volume==(32768 if bank else 129024)
    assert moves==((1 if bank else 6) if mode=='bulk' else volume//128)
    assert charge==cost*volume
    pairs['bank' if bank else 'switch'].append((moves,elapsed-18,wall))
  for op,obs in pairs.items():
   assert len(obs)==(6 if op=='bank' else 12)
   (n,cycles),={(a,b) for a,b,_ in obs}
   if cost:assert cycles==base[mode,op]+cost*(32768 if op=='bank' else 129024)
   else:base[mode,op]=cycles
   print(f'| {op} | {mode} | {cost} | {n} | {cycles} | {cycles/7372:.4f} | {median(x[2] for x in obs)/1000:.2f} |')
assert len(inputs)==1
print('\nEach row covers three boots with two test cycles each. Both directions contribute to switch medians. Host intervals include instrumentation.\n')
print('Raw marker, T including 18 marker T, commands, added T, copy ns, rejections, host interval ns, bytes.\n\n~~~')
print(*inputs,*raw,sep='\n')
print('~~~')
