from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble, ROOT
from build_banked_floppies import FORMATS
from fdf_format import select_fdf

d=P(__file__).resolve().parent
def read(name):return (d/name).read_text()
s=P('mapper.mac').read_text()
s=s[:s.index('; Only the two')]+read('reader.mac')+s[s.index('VALID:')+7:]
s=s.replace('SHIFT:  SRL C','        OR A\n        INC B\n        JR TEST\nSHIFT:  SRL C').replace('        DJNZ SHIFT','TEST:   DJNZ SHIFT')
s=s.replace('        INC A\n        LD (FD_SECTOR),A','        ADD A,(IX+80)\n        JP C,FD_BAD\n        LD (FD_SECTOR),A')
assert 'ADD A,(IX+80)' in s
v=P('probe.mac').read_text()
v=v[:v.index('        LD IX,1')]+read('vectors.mac')+v[v.index('BRIDGE:'):v.index('LAST:')]+'LAST:\nCASES: DW '+'\n        DW '.join(FORMATS)+'\n'
count=0
for name in FORMATS:
 f=select_fdf(ROOT/'metadata/DISK.FDF',name)
 assert sorted(f.sector_ids)==list(range(min(f.sector_ids),min(f.sector_ids)+f.physical_sectors))
 v+=name+':\n'
 for t in (0,f.raw_tracks-1):
  cyl,side=divmod(t,f.sides)
  for r in range(f.spt):
   slot,quarter=divmod(r,1<<f.size_code)
   sid=f.sector_ids[slot]+(side*f.physical_sectors if f.flags&8 else 0)
   row=[t,r,t if f.flags&4 else cyl,cyl,side,sid,128+8*f.size_code+quarter]
   v+='        DB '+','.join(map(str,row))+'\n'
   count+=1
 v+='        DB 255\n'
with TemporaryDirectory() as tmp:
 def asm(name,text,base=256):
  P(name+'.mac').write_text(text)
  return assemble(P(tmp),'z80asm',name,text,base)[0]
 code=asm('ids',s,512)
 assert len(code)<=512
 P('fdf.bin').write_bytes(code.ljust(512,b'\xa5'))
 binary=asm('vectors',v+'        END\n')
 import struct
 start=len(binary)-7*count-3*len(FORMATS)
 pos=start+2*len(FORMATS)
 for name,addr in zip(FORMATS,struct.unpack_from('<20H',binary,start)):
  assert addr==pos+256
  pos+=14*select_fdf(ROOT/'metadata/DISK.FDF',name).spt
  assert binary[pos]==255
  pos+=1
 P('vectors.bin').write_bytes(binary)
 P('writer.bin').write_bytes(asm('writer','        ASEG\n        ORG 0100H\n'+read('writer.mac')))
 print('IDS mapper',len(code),'vectors',count,flush=True)
p=P('run.py')
r=p.read_text().replace(" print('pages',",read('media.inc')+" print('pages',")
r=r.replace('config /set','cfgids /set').replace("   if n==0:\n    run(\"cfgids",'''   if n==0:
    device='usb0' if rc else 'host'
    run('config /set p '+device+' mmf055','Drive changed')
    run('rowcheck o','ROW PASS')
    for i,name in enumerate(FORMATS):
     run('cfgids /set p '+device+' '+name.lower(),'Drive changed')
     run('vectors '+chr(97+i),'IDS PASS')
    run("cfgids''')
assert 'run(\'vectors ' in r
p.write_text('from build_banked_floppies import FORMATS\n'+r)
