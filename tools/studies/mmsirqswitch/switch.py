if __import__("os").getenv("BASELINE"):quit()
from pathlib import Path as P
import subprocess,os
subprocess.run(['z80asm','-fb','-obr.bin','-lbr.lst','../../mmsirqswitch/bridge.mac'],check=True)
p=P('run.py')
s=p.read_text()
i=s.index(' assert len(sw)==768')
s=s[:i]+''' br=Path('br.bin').read_bytes()
 assert len(br)<=122+37
 assert a[0x5e00:0x5e8c]==b'\\xff'*140 and a[0x5c1b:0x5c40]==b'\\xff'*37
 a[0x5e00:0x5e7a]=br[:122]
 a[0x5c1b:0x5c1b+len(br)-122]=br[122:]
 for offset,old,dest in [(0x5e8c,'c30ff4',0xfd00),(0x5a46,'ed73fbfb',0xfd43),(0x5aa5,'ed7bfdfb',0xfd59)]:
  assert a[offset:offset+len(old)//2]==bytes.fromhex(old)
  a[offset:offset+3]=struct.pack('<BH',195,dest)
''' +s[i:]
p.write_text(s)
p=P('dispatch.mac')
s=p.read_text()
old='        LD A,1\n        LD (0FDC6H),A'
assert s.count(old)==1
p.write_text(s.replace(old,'        DS 5,0'))
