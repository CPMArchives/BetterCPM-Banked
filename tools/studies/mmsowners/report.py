"""Generate measurements from tools/studies using two run suffixes."""
from pathlib import Path as P
import subprocess as sp,sys,hashlib
assert __debug__
cases=['Empty','Mixed, four objects','After transfer','After FREE','After FREEALL','Full-size reservation','Released','1,024 objects','4,590 objects','4,078 survivors','Plus 37-run reservation','512 survivors','Empty again']
print('''# Per-owner accounting results

Measured marker intervals converted to ms at 7.372 MHz. Each cell is total / longest measured call. Totals include clearing the 1 KiB array and probe overhead. Single uses its full interval as an upper estimate of the time inside the call. Batch and page totals include instrumentation between calls. Validation, formatting and the before/after INFO calls are outside the intervals.
''')
raw=[]
for v in ('cp','rc'):
 print('## '+('cpmsim EXX' if v=='cp' else 'RC2014 RomWBW')+'\n')
 results=[]
 for x in ('single','batch','page','control','regression','batreg'):
  suffix=sys.argv[2 if x in ('batch','control') else 1]
  d=P('owners-'+v+'-'+x+'-'+suffix)/v
  out=sp.check_output([sys.executable,str(P('mmsowners/check.py').resolve()),v,x],cwd=d,text=True)
  base=d/('boot-study-'+v+'63')
  trace=base.with_suffix('.trace').read_bytes()
  digest=hashlib.sha256(trace).hexdigest()
  raw.append(out.strip()+'\ntrace SHA-256 '+digest)
  if x in ('single','batch','page'):
   data=[[int(k)/7372 for k in p.split('/')] for p in out.split()[3:]]
   assert len(data)==len(cases)
   results.append(data)
 print('| Fixture | Single | Batch | Page |\n|---|---:|---:|---:|')
 for i,label in enumerate(cases):
  print('|',label,'|',' | '.join(f'{data[i][0]:.2f} / {data[i][1]:.2f}' for data in results),'|')
 print()
print('## Verified T-states and original trace digests\n\nThe number after each variant is the banked image length before cp padding. Entries follow table order. Each pair of cycles matched. The digest includes untimed boot and console intervals which may vary across runs. Reproduction generates full traces locally.\n\n~~~text')
print('\n\n'.join(raw))
print('~~~')
