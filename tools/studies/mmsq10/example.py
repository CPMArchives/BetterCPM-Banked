"""Assemble the draft example and substitute it only in a disposable route run."""
from pathlib import Path as P
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
import os
spec=(P(os.environ['REPO'])/'specifications/MMS-Q10-INTERFACE.md').read_text()
src=spec.split('```asm\n')[1].split('```')[0]
with TemporaryDirectory() as w:
 code,_=assemble(P(w),'z80asm','free',src,256)
assert len(code)<0x1000
# Temporary launcher provides the earlier lab's owner byte before running the example.
# Move only the first LD SP,nn to the launcher and jump back after it.
assert code[0]==0x31
entry=0x100+len(code)
launch=bytes.fromhex('3e013220b8')+code[:3]+bytes.fromhex('c30301')
P('q10.bin').write_bytes(bytes([0xc3])+entry.to_bytes(2,'little')+code[3:]+launch)
print('example bytes',len(code),flush=True)
p=P('run.py')
s=p.read_text()
for a,b in [("Path('detect.bin').read_bytes()","Path('q10.bin').read_bytes()"),('DISC unavailable','MMS unavailable'),('DISC API 1.0','Free bytes 00[0-7][0-9A-F]{5}h')]:
 assert a in s,a
 s=s.replace(a,b)
p.write_text(s)
