"""Check guest results rather than treating a prompt as success."""
from pathlib import Path
import re,struct
def log(path):return Path(path).read_text(encoding='latin1').replace('\r','')
def field(s,k):return bytes.fromhex(re.findall('^'+k+'=([A-F0-9]+)',s,re.M)[-1])
def shell(s,low=False):
 assert s.count('RSX updated')==14 and s.count('RSX rejected')==1
 assert s.count('62 KiB COM passed' if low else 'PASS 64512 through FCFFh')==2
 assert 'RCP.CPX' in s
def clean(s,total,free,maximum):
 e=field(s,'exhaust')
 assert e[:11]==bytes.fromhex('0900000009000500000000'),e
 before,after=struct.unpack_from('<6I',e,21),struct.unpack_from('<6I',e,55)
 assert before==(total,0,total-maximum-8704,8704,0,maximum),before
 assert after==(total,free,total-free-8704,8704,0,0),after
 assert e[-12:]==struct.pack('<HIHI',0xc06,0,0xc06,maximum)
for k in ['cplain','rplain','clow','rlow','cbank12','cbank13','cbank14','cbank15','cbad','rbad']:
 s=log('logs/'+k+'.txt')
 assert field(s,'detect')[-2:]==b'\xff\xff'
 assert field(s,'raw')[:22]==bytes(22)
 assert 'No MMS' in s
 if k in ['cplain','rplain','clow','rlow','cbank12']:shell(s,k.endswith('low'))
for k in ['cplain','rplain','clow','rlow','cbank12']:
 assert 'Local fallback passed' in log('control/logs/'+k+'.txt')
for k in ['c1','r1','clow','rlow','cbank12','rbad']:
 s=log('zero/logs/'+k+'.txt')
 assert 'Zero guards passed' in s
 if k.endswith('1'):assert 'release\n03' in s
for k in ['c1','c2','c3','c4','cfull','r1','r2','r3','r4','rfull']:
 s=log('fixed/logs/'+k+'.txt')
 total=253952 if k=='rfull' else (4 if k.endswith('full') else int(k[1]))*32768
 free=total-8704-(256 if k=='rfull' else 128)
 maximum=free-256
 clean(s,total,free,maximum)
 shell(s)
 assert 'failed' not in s and 'FAIL' not in s
 assert s.count('Sweep passed')==1+(maximum>=65536)
 assert s.count('QC PASS')==2 and 'PHASE PASS' in s and 'Lifetime passed' in s and 'ASM SDK PASS' in s
 assert s.count(f'Free bytes {free:08X}h')>=3
 assert field(s,'stub')[:30]==bytes.fromhex('090505050505050509060000000501010204030303003412785600F9CDAB')
 window=int(re.search(r'([0-9A-F]{3})MAP boundary passed',s)[1],16)*128
 if k not in ['r4','c4']:
  p=log('bounded/logs/'+k+'.txt')
  clean(p,total,free,maximum)
  assert '00000000 Fragment reuse passed' in p and 'failed' not in p
  assert ('64K granted' if maximum>=65536 else 'Local fallback passed') in p
  assert f'Free bytes {free:08X}h' in p
 print(k,total,free,maximum,window)
assert field(log('control/logs/cfull.txt'),'exhaust')[0]==0
assert field(log('control/logs/rfull.txt'),'exhaust')[:11]==bytes([13])*11
for n,c in [(2,'F'),(3,'P')]:assert '\n'+c+'\n' in log(f'zero/logs/model{n}.log')
for f in ['baseline-results','repair/results']:
 cases=log(f).splitlines()
 assert len(set(cases))==29 and all(x.endswith(' 0') for x in cases),cases
print('Control failures reproduced. Repaired cases passed.')
