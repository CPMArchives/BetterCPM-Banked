from pathlib import Path as P
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
with TemporaryDirectory() as t:
 data,_=assemble(P(t),'z80asm','all180',P(__file__).with_name('all.mac').read_text(),256)
 P('all.bin').write_bytes(data)
p=P('run.py')
s=p.read_text().replace(" config=getcom", " put(b'ALL180  COM',Path('all.bin').read_bytes())\n config=getcom")
s=s[:s.index("  def survey():")]+"""  run('all180','SWEEP PASS')
  run('admtst','MMS PASS')
  run('all180 y','SWEEP PASS')
  run('big','PASS 64512')
  print('PASS sweep',tag,flush=True)
"""+s[s.rindex(' finally:'):]
s=s.replace("else 18)","else 300)")
p.write_text(s)
