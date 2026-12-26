from pathlib import Path as P
import sys
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
root=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
with TemporaryDirectory() as t:
 q,_=assemble(P(t),'z80asm','query',(root/'query.mac').read_text(),256)
 P('query.bin').write_bytes(q)
 d,_=assemble(P(t),'z80asm','detect',(root/'detect.mac').read_text(),256)
 P('detect.bin').write_bytes(d)
p=P('gen.py')
s=p.read_text()
# Add the high-memory publisher only to ADMTST, after admission checks.
announce="""        LD HL,PUBLISH
        LD DE,0C000H
        LD BC,PUBEND-PUBLISH
        LDIR
        CALL 0C000H
"""
publisher=(root/'pub.mac').read_text().strip()
s=s.replace("        LD DE,OK\n        JR EXIT","{announce}        LD DE,OK\n        JR EXIT",1)
s=s.replace("OK:     DB 'MMS PASS$'", "OK:     DB 'MMS PASS$'\n{publisher}")
s=s.replace('  text=values(', '  announce='+repr(announce)+" if name=='install' else ''\n  publisher=f"+repr(publisher)+" if name=='install' else ''\n  text=values(")
p.write_text(s)
p=P('run.py')
s=p.read_text().replace(" config=getcom", """ print('VER sha256',hx(getcom(b'VER     COM')),flush=True)
 assert a[x+0x13e8:x+0x1400]==bytes.fromhex('0e26c30060')+bytes(19)
 put(b'CHECK   COM',Path('query.bin').read_bytes())
 put(b'DETECT  COM',Path('detect.bin').read_bytes())
 config=getcom""")
survey="""  def survey():
   run('ver /v')
   run('check','CHECK DONE')
   run('detect','DISC ')
  survey()
"""
s=s.replace("  run('admtst','MMS PASS')",survey+"  run('admtst','MMS PASS')\n  survey()",1)
s=s.replace("    run('cold')","    survey()\n    run('cold')\n    survey()")
s=s.replace("    run('admtst','MMS PASS')","    run('admtst','MMS PASS')\n    survey()")
s=s.replace("  assert t.data.count(b'FDF PASS')","  survey()\n  assert t.data.count(b'FDF PASS')")
p.write_text(s)
if sys.argv[2]=='extra':
 # Negative control on the factory kernel. Then exercise a simulated legacy
 # pointer result and two version replies via disposable high-memory guest code.
 src="""        ASEG
        ORG 0100H
        LD SP,0BE00H
        DI
        LD HL,ENTRY
        LD DE,0C000H
        LD BC,LAST-ENTRY
        LDIR
        CALL 0C000H
        JP 0
ENTRY:  LD A,{system}
        OUT ({port}),A
        LD HL,0C000H+PATCH-ENTRY
        LD DE,013E8H
        LD BC,LAST-PATCH
        LDIR
        LD A,{app}
        OUT ({port}),A
        RET
PATCH:  {patch}
LAST:
        END
"""
 cases={}
 for name,patch in [('LEGACY',"""CP 180
        JR NZ,PREV
        LD HL,0D123H
        LD A,L
        LD B,H
        RET
PREV:   LD C,38
        JP 06000H"""),('MINOR',publisher.split('PATCH:  ')[1].split('PUBEND:')[0].replace('0100H','0107H')),('MAJOR',publisher.split('PATCH:  ')[1].split('PUBEND:')[0].replace('0100H','0200H'))]:
  with TemporaryDirectory() as t:
   binary,_=assemble(P(t),'z80asm',name.lower(),src.format(system=50 if rc else 0,app=52 if rc else 1,port=120 if rc else 21,patch=patch),256)
   P(name+'.bin').write_bytes(binary)
   cases[name]=name.ljust(8)+'COM'
 a=s.index(" print('pages'")
 s=s[:a]+""" a[:o+0x20000]=factory.read_bytes()[:o+0x20000]
 assert a[o+0x7f80+0x13e8:o+0x7f80+0x1400]==bytes.fromhex('0e26c30060')+bytes(19)
"""+''.join(f" put(b'{file}',Path('{name}.bin').read_bytes())\n" for name,file in cases.items())+s[a:]
 s=s[:s.index("  run('admtst'")]+"""  for fixture in ('legacy','minor','major'):
   run(fixture)
   survey()
  run('big','PASS 64512')
  print('PASS extra',tag,flush=True)
"""+s[s.rindex(' finally:'):]
 p.write_text(s)
