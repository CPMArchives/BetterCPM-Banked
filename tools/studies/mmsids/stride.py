"""A second encoding experiment. Keep the original negative case separate."""
from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble,ROOT
from fdf_format import select_fdf

d=P(__file__).resolve().parent
w=(d/'writer.mac').read_text().replace('        JR NZ,EXIT\n        LD (IY+96),D\n        LD (IY+97),0D1H','''        LD C,0D1H
        JR Z,STORE
        LD A,(IX+55)
        DEC A
        ADD A,A
        ADD A,D
        JR C,EXIT
        CP E
        JR NZ,EXIT
        POP HL
        PUSH HL
        LD B,(IX+55)
PARITY: LD A,(HL)
        XOR D
        AND 1
        JR NZ,EXIT
        INC HL
        DJNZ PARITY
        INC C
STORE:  LD (IY+96),D
        LD (IY+97),C''')
s=P('ids.mac').read_text().replace('        CP 0D1H\n        JR NZ,REJECT','        SUB 0D1H\n        CP 2\n        JR NC,REJECT').replace('        ADD A,(IX+80)','''        BIT 0,(IX+81)
        JR NZ,ADDID
        ADD A,A
ADDID:  ADD A,(IX+80)''')
v=P('vectors.mac').read_text().split('CASES:')[0]+'CASES: DW MMF007\n        DW MMF015\n'
for name in ['MMF007','MMF015']:
 f=select_fdf(ROOT/'metadata/DISK.FDF',name)
 v+=name+':\n'
 for t in (0,f.raw_tracks-1):
  for r in range(f.spt):
   slot,q=divmod(r,4)
   v+='        DB '+','.join(map(str,[t,r,t//2,t//2,t%2,f.sector_ids[slot],144+q]))+'\n'
 v+='        DB 255\n'
with TemporaryDirectory() as tmp:
 def asm(name,text,addr=256):
  return assemble(P(tmp),'z80asm',name,text,addr)[0]
 code=asm('stride',s,512)
 print('stride size',len(code),flush=True)
 assert len(code)<=512
 P('fdf.bin').write_bytes(code.ljust(512,b'\xa5'))
 P('writer.bin').write_bytes(asm('step','        ASEG\n        ORG 0100H\n'+w))
 P('vectors.bin').write_bytes(asm('cases',v+'        END\n'))
# Isolate the sector pattern using EXM 1 in the disposable MMF015 fixture.
p=P('run.py')
r=p.read_text()
patch=(d/'extra.inc').read_text()
patch=patch[:patch.index(' for name in')]+""" j=next(k for k in range(128,128+64*fdb[8],64) if fdb[k:k+8]==b'MMF015  ')
 assert fdb[j+44]==0
 fdb[j+44]=1
"""+patch[patch.index(' fdb[14:16]'):]
r=r.replace(" print('pages',",patch+" print('pages',")
r=r[:r.index('  for n in range(2):')]+'''  device='usb0' if rc else 'host'
  for name,letter in [('mmf007','a'),('mmf015','b')]:
   run('cfgids /set p '+device+' '+name,'Drive changed')
   run('vectors '+letter,'IDS PASS')
  run('config /save','Drive assignments saved')
  run('cold')
  run('admtst','MMS PASS')
  run('vectors b','IDS PASS')
  run('big','PASS 64512')
  assert t.data.count(b'IDS PASS')==3
  print('PASS stride',tag,flush=True)
'''+r[r.rindex(' finally:'):]
p.write_text(r)
