"""Run from tools/studies after the paired disposable j11 builds."""
import re
import os
from pathlib import Path as P
assert __debug__
spec=P('../../specifications/MMS-Q10-INTERFACE.md').read_text()
assert re.findall(r'^## Q10\.(\d+) ',spec,re.M)==list(map(str,range(1,11)))
for target in re.findall(r'\]\(([^)]+)\)',spec):
 assert (P('../../specifications')/target).exists(),target
keys={}
for row in spec.splitlines():
 if not re.match(r'^\| \d+ \| [A-Z]+ \| \d+ \|',row):continue
 op,name,length,inputs,outputs=[x.strip() for x in row.split('|')[1:-1]]
 op,n=int(op),int(length)
 assert (op,n) not in keys
 keys[op,n]=name
 pos=2
 for off,w in re.findall(r'@(\d+):(\d+)',inputs+outputs):
  assert int(off)==pos
  pos+=int(w)
 assert pos=={2:14,3:14,14:2}.get(op,n) or (op,n,pos)==(10,34,2)
assert len(keys)==16 and keys[10,4]=='INFO' and keys[14,0]=='UNMAP'
forms=bytes(n for op,n in keys if op<14 and (op,n)!=(10,4))
assert list(dict.fromkeys(x for x,n in keys))==list(range(15))
assert [keys[i,n] for i,n in enumerate(forms)]=='ALLOC FREE READ WRITE FILL COPY QUERY RESIZE RESERVE TRANSFER INFO FREEALL MAXALLOC MAP'.split()
pos=2
for off,w in re.findall(r'^\| (\d+) \| (\d+) \|',spec.split('### Basic INFO')[1].split('### Owner INFO')[0],re.M):
 assert int(off)==pos
 pos+=int(w)
assert pos==34 and 128*12==1536 and 0xfd00-1536==0xf700 and 0xfd00-192==0xfc40
print('Ten topics, 15 operations, two INFO forms, field spans and common bounds checked')
for v in ('cp','rc'):
 d=P(f'integrate-j11{v}-{v}-single-fit')/v
 listing=(d/f'boot-study-{v}63.resident.lst').read_text().splitlines()
 p=next(i for i,x in enumerate(listing) if 'FORM:   DB' in x)
 assert bytes.fromhex(' '.join(x[6:17] for x in listing[p:p+4]))==forms
 log=(d/f'boot-study-{v}63.log').read_bytes()
 assert log.index(b'MMS unavailable')<log.index(b'Free bytes 007FC280h')
 assert log.count(b'PASS 64512 through FCFFh')==2
 msg=(P(os.environ['SAFE'])/'j11'/v).read_text()
 assert 'PASS ABI' in msg and 'example bytes 343' in msg
 assert ('\nsize 512\n' if v=='cp' else 'with pre-save and scratch 506') in msg
 print(v, list(forms),'match. Example with owner fixture: unavailable then',0x7fc280,'free bytes. BIG twice.')
# Run the parent route oracle for the tail-jump profile, using the example guest.
parent=P('mmsirqroutes/report.py').read_text()
parent=parent[:parent.index('kinds=')]+"kinds=('j11',)\n"+parent[parent.index('for v in'): ]
parent=parent.replace("k=='f0t'","k=='j11'").replace('14 boots passed','2 boots passed')
exec(compile(parent,'mmsirqroutes/report.py','exec'),{})
