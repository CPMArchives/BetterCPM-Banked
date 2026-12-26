from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
from hashlib import sha256
import sys
root=P(__file__).resolve().parent
with TemporaryDirectory() as tmp:
 d,_=assemble(P(tmp),'z80asm','guard',(root/'guard.mac').read_text(),256)
assert d.count(bytes.fromhex('0eb4'))==1
print('guard',len(d),sha256(d).hexdigest())
P('detect.bin').write_bytes(d)
if 'negative' in sys.argv:
 for hexstr in ('c390fec339ffc33cffc394fec398fe','c39afdc39ffdc3a4fdc3a9fdc3aefd'):
  k=d.index(bytes.fromhex(hexstr))+14
  d=d[:k]+bytes([d[k]^1])+d[k+1:]
 P('negative.bin').write_bytes(d)
 p=P('run.py')
 s=p.read_text().replace(" put(b'DETECT", " put(b'NEG     COM',Path('negative.bin').read_bytes())\n put(b'DETECT").replace("   run('detect','DISC ')","   run('neg','DISC skipped')\n   run('detect','DISC ')")
 p.write_text(s)
