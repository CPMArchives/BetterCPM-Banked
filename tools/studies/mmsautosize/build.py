"""Reuse shared-window clients with independent expected sizes. Only the Z80 sets the reservation."""
import os
from pathlib import Path as P
assert os.getenv('SCAN','0')=='0' and os.getenv('VARIANT','fast')=='fast'
tail=int(os.environ.get('TAIL','0'))
assert tail in (0,127,128,129,1025)
expected=57+max(1,(tail+127)//128)
src=P('../../mmsshare/build.py').read_text()
exec(src.replace('reserved=58',f'reserved={expected}'))
# Replace every size-specific input to the service with an unset word.
edit('dispatch.mac',f'FREEU: DW {65472-reserved}','FREEU: DW 0')
edit('dispatch.mac',f'        LD BC,{reserved+64}\n        ADD HL,BC','METACT: LD BC,0\n        ADD HL,BC')
edit('dispatch.mac',f'        LD BC,{65472-reserved}\n        OR A','EMPTYCT: LD BC,0\n        OR A')
s=P('dispatch.mac').read_text()
# The transient loader populates the last bitmap page in MBUF before BOOT.
edit('dispatch.mac',s[s.index('\nPIN:'):s.index('        LD BC,63\n        LD DE,MBUF')],'\nPIN:    ')
edit('audit.mac','LD HL,02080H',f'LD HL,{(7+reserved)*128}')
edit('gen.py'," assert 0<len(helper)<=128",""" minimum=len(helper)
 assert 0<minimum<=127
 extra=int(__import__('os').environ.get('TAIL','0'))
 if extra:
  assert extra>=minimum
  helper+=bytes([0x6d])*(extra-minimum)
 print('linked minimum',minimum,'actual tail',len(helper),'body hash',__import__('hashlib').sha256(data).hexdigest(),flush=True)""")
# DE points just beyond the packed image copied by the caller. The service tail
# starts after the FDF block, prefix and linked body. No host-computed unit count.
edit('gen.py',"origin(0xc000)+f'''        CALL CLAIM","""origin(0xc000)+f'''        CALL BOUNDS
        JP C,FAILR
        CALL CLAIM""")
edit('gen.py','LD BC,{len(helper)}','LD BC,(TLEN)')
edit('gen.py','        LD HL,STUB',"""        LD HL,(TLEN)
        LD DE,02000H+127
        ADD HL,DE
        ADD HL,HL
        LD A,H
        SUB 7
        LD B,A
        ADD A,64
        LD L,A
        LD H,0
        JR NC,NOCARRY
        INC H
NOCARRY: LD ({sym['METACT']+1}),HL
        EX DE,HL
        LD HL,0
        OR A
        SBC HL,DE
        LD ({sym['FREEU']}),HL
        LD ({sym['EMPTYCT']+1}),HL
        LD HL,{0x1f00+128-(16 if rc else 32)}
        LD A,128
NEXTBIT: LD C,A
        OR (HL)
        LD (HL),A
        LD A,C
        RLCA
        JR NC,SAME
        INC HL
SAME:   DJNZ NEXTBIT
        LD HL,STUB""")
edit('gen.py','CLAIM:  LD A,(FREEP)',"""BOUNDS: LD A,D
        CP 0FDH
        CCF
        RET C
        EX DE,HL
        LD DE,RES+{512+len(data)}
        OR A
        SBC HL,DE
        RET C
        LD (TLEN),HL
        LD DE,{minimum}
        SBC HL,DE
        RET C
        LD HL,{0x2000 if rc else 0x6000}
        LD DE,(TLEN)
        SBC HL,DE
        RET
TLEN:   DW 0
CLAIM:  LD A,(FREEP)""")
edit('gen.py','        LD A,{app}\n        OUT ({port}),A\n        RET\nBOUNDS:', '        LD A,{app}\n        OUT ({port}),A\n        OR A\n        RET\nBOUNDS:')
edit('gen.py','LD BC,{len(blob)}\n        LDIR\n        CALL 0C000H','LD BC,{len(blob)}\n        LDIR\n        CALL 0C000H\n        JP C,BAD')
# Exercise malformed ends against the same loader prefix with a live slot.
edit('gen.py',' empty[-2]=0',""" first=lsym['RES']+512+len(data)
 print('loader',lsym['RES']-0xc000,'loader hash',__import__('hashlib').sha256(install[:lsym['RES']-0xc000]).hexdigest(),flush=True)
 neg=''
 for stop in [first-1,first,first+minimum-1,0xffff]+([first+8193] if rc else []):
  neg+=f'        LD DE,{stop}\\n        CALL 0C000H\\n        RET NC\\n        LD A,({lsym["FREEP"]})\\n        CP {meta}\\n        RET NZ\\n'""")
edit('gen.py','        CALL 0C000H\n        EI\n        RET NC',""" {neg}        XOR A
        LD ({lsym['FREEP']}),A
        LD DE,{first+minimum}
        CALL 0C000H
        EI
        RET NC""".lstrip())
# Confirm every additional linked byte survived the workload.
edit('gen.py'," Path('noslot.bin').write_bytes", """ if extra>minimum:
  f=Path('audit.mac')
  f.write_text(f.read_text().replace('        LD HL,0\\n        LD D,1',f'''        LD HL,{8192+minimum}
        LD BC,{extra-minimum}
GUARDX: LD A,(HL)
        CP 109
        JR NZ,HOME
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,GUARDX
        LD HL,0
        LD D,1'''))
 Path('noslot.bin').write_bytes""")
