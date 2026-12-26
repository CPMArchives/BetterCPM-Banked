# Use the same interpreter and add a guarded hole and extent witness.
from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
import sys
sys.path.insert(0,str(P(__file__).resolve().parent.parent/'mmscounts'))
import cases
from fragmentcases import script
src=P('wide.mac').read_text().split('TABLE:\n')[0]+'TABLE:\n'+script()+'\n        END\n'
P('wide.mac').write_text(src)
with TemporaryDirectory() as tmp:
 P('wide.bin').write_bytes(assemble(P(tmp),'z80asm','wide',src,256)[0])
p=P('dispatch.mac')
s=p.read_text()
needle='        JR RESOLVE\nINRUN:'
assert needle in s
p.write_text(s.replace(needle,'        LD A,206\n        OUT (115),A\n        NOP\n'+needle))
if P.cwd().name=='rc':
 p.write_text(p.read_text().replace('MASKS: DB','        DS 4,0\nMASKS: DB'))
