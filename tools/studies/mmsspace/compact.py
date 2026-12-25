"""Change only disposable, generated copies of the MAP test."""
from pathlib import Path
import sys
profile,mode=sys.argv[1:]
assert mode in ('pack','short','move','base')
if mode=='base':sys.exit()
s=Path('services.mac').read_text()
g=Path('gen.py').read_text()
p=Path('dispatch.mac').read_text()
assert s.count('LD DE,8\n')==3 and s.count('LD DE,TABLE')==1
assert s.count('SLA L\n        RL H')==3
assert 'LD BC,8\n        LDIR\n        POP IX\n        OR A' in p
move=mode=='move'
cap=32 if mode=='short' else 128
# QUERY gets slot-1 in A. 8*i - i never exceeds 217, H remains zero.
s=s.replace('LD DE,8\n','LD DE,7\n').replace('LD DE,TABLE','SUB L\n        NEG\n        LD L,A\n        LD DE,TABLE')
s=s.replace('SLA L\n        RL H','ADD HL,HL')
s=s.replace('REMAIN: DW 0','REMAIN EQU LEFT').replace('REPL:   DW 0','REPL EQU POS')
s=s.replace('LD A,128\n        DEC H',f'''LD A,(MODE)
        CP 3
        LD A,128
        JR NZ,MAXPART
        LD A,{cap}
MAXPART: DEC H''')
p=p.replace('LD BC,8\n        LDIR\n        POP IX\n        OR A','LD BC,7\n        LDIR\n        XOR A\n        LD (DE),A\n        POP IX')
s=s.replace('TABLE:  DS 256','TABLE:  DS 224').replace('SAVED:  DS 128',f'SAVED:  DS {cap}')
# d is the decrease before DISPATCH, including the smaller SAVED if used.
d=32+128-cap
if move:
 s=s.replace('TABLE:  DS 224','TABLE EQU 01E00H').replace('SAVED:  DS 128','SAVED EQU 01F00H')
 p=p.replace('SHADOW: DS 128','SHADOW EQU 01F80H')
 d=384
 g=g.replace('LD HL,STUB','''LD HL,01E00H
        LD DE,01E01H
        LD BC,223
        LD (HL),0
        LDIR
        LD HL,STUB''')
# The reply costs one byte. SHADOW follows DISPATCH.
gain=d-1+128*move
# DATA0 moves forward four bytes as two pairs of words now share space.
g=g.replace('1445',str(1445-d)).replace('bytes(551)',f"bytes({551-d-4})")
g=g.replace("Path('../high.mac').read_text()",f"Path('../high.mac').read_text().replace('0DA5H','0{0xda5-d:03X}H')")
# Rebase the cpmsim EXX and DMA helpers with the end of the image.
for addr in [0xfc5,0xfab]:
 for n in (addr,addr-2048):g=g.replace(hex(n),hex(n-gain))
 old,new=f'0{addr:X}H',f'0{addr-gain:X}H'
 s=s.replace(old,new)
 if profile=='cp':
  path=Path('cp.mac')
  path.write_text(path.read_text().replace(old,new))
Path('services.mac').write_text(s)
Path('gen.py').write_text(g)
Path('dispatch.mac').write_text(p)
