"""Capacity check only. No disk writes, installation or execution."""
import tempfile,sys
from pathlib import Path
from check_banked_calls import assemble
src=Path('tools/ccp15/install.inc').read_text()
prefix="""        ASEG
        ORG {start}
FCB EQU 02940H
ACTIVE EQU 02890H
OKMSG EQU 02933H
SHOW EQU 02904H
ERROR EQU 02901H
VCRC EQU 01199H
"""
with tempfile.TemporaryDirectory() as td:
 def code(label,start,body):
  return assemble(Path(td),'z80asm',label,prefix.format(start=start)+body+'        END\n',start)[0]
 old=code('old',0x2493,src)
 moved=code('moved',0x2a0a,src.replace('02A0AH','0245CH').replace('02A0CH','0245EH'))
 assert len(old)==len(moved)==151 and 0x2a0a+len(moved)<=0x2ab3
 assert 0x245c+257==0x255d and 0x255d+6<=0x2566
 images=sorted(Path(sys.argv[1]).glob('*/*/drivers.img'))
 assert len(images)==13
 for image in images:
  data=image.read_bytes()
  host=32768+29056-0x1e00
  assert data[host+0x245c:host+0x248d]==bytes(range(49))
  assert data[host+0x248d:host+0x2493]==bytes.fromhex('c30f17c3a038')
  assert data[host+0x2493:host+0x252a]==old,image
  print(image.parent.parent.name,image.parent.name,'matched')
 print('Installer',len(moved),'bytes. Remaining',0x2ab3-(0x2a0a+len(moved)),'and',0x2566-(0x255d+6),'bytes.')
