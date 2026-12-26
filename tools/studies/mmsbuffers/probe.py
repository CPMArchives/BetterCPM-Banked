from check_banked_calls import assemble
from tempfile import TemporaryDirectory
from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
for name,addr,first,stop,pack,top,snap in [
 ('low',0xe400,256,0xe000,0xe000,0xe200,0xe800),
 ('high',0x2000,0xb000,0xfd00,0xaa00,0xb000,0x4000)]:
 with TemporaryDirectory() as tmp:
  vals=dict(FIRST=first,SPAN=stop-first,PACK=pack,TOP=top,SNAP=snap,SCRATCH=snap+1024,
            DISPATCH=0x4a3,GATE=0xfd8c if sys.argv[1]=='rc' else 0xffef)
  s=''.join(f'{k} EQU {v}\n' for k,v in vals.items())+f'        ASEG\n        ORG {addr}\n'+(root/'probe.mac').read_text()
  if name=='low':
   s=s.replace('; Nonempty local', (root/'extra.mac').read_text()+'; Nonempty local')
  payload,_=assemble(P(tmp),'z80asm',name,s,addr)
  assert addr+len(payload)<snap
  start,_=assemble(P(tmp),'z80asm','launch',f"""        ASEG
        ORG 0100H
        DI
        LD HL,IMAGE
        LD DE,{addr}
        LD BC,{len(payload)}
        LDIR
        JP {addr}
IMAGE:  DB 0
        END
""",256)
  P(name+'.bin').write_bytes(start[:-1]+payload)
p=P('run.py')
s=p.read_text().replace(" print('pages',",""" put(b'LOW     COM',Path('low.bin').read_bytes())
 put(b'HIGH    COM',Path('high.bin').read_bytes())
 print('pages',""")
s=s[:s.index('  for n in range(2):')]+"""  for name in ['low','high']:
   run(name,'BUFFER (PASS|FAIL)')
   assert b'BUFFER FAIL' not in t.data
  run('big','PASS 64512')
  print('PASS coverage',tag,flush=True)
"""+s[s.rindex(' finally:'):]
p.write_text(s)
