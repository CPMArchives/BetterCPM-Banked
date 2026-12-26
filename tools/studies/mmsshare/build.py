"""Back the final managed window with the service mapping. No emulator changes."""
from pathlib import Path as P
src=P('../../mmsrelocate/build.py').read_text()
exec(src[:src.index('# Move the whole')]+src[src.index('# The same initializer'):])
units=128 if rc else 256
reserved=58
avail=(65472-reserved)*128
maximum=avail-256
edit('mixsrc.mac','0DF00H',str(maximum%65536))
edit('hi.mac','0DE00H',str(maximum%65536-256))
edit('start.mac','128,0,0,224,127,0,0,32,0','128,0,'+','.join(map(str,avail.to_bytes(4,'little')+((reserved+64)*128).to_bytes(3,'little'))))
edit('dispatch.mac','FREEU: DW 65472',f'FREEU: DW {65472-reserved}')
edit('dispatch.mac','LD BC,64\n        ADD HL,BC',f'LD BC,{reserved+64}\n        ADD HL,BC')
edit('dispatch.mac','        LD A,63\nBINIT:', '        CALL PIN\nBINIT:')
edit('dispatch.mac','RREC:   LD HL,0','RREC:   JP GETP\nNORMALR: LD HL,0')
edit('dispatch.mac','WREC:   LD HL,0','WREC:   JP PUTP\nNORMALW: LD HL,0')
edit('dispatch.mac','        LD (SELECTOR),A', '''        CALL PAGESEL
        LD (SELECTOR),A''')
# These helpers reside beyond shadow. Assemble with the rest, append after template separately.
sel="""        JR NC,PLAIN
        CP 255
        RET NZ
        LD A,120
        LD (POST+1),A
        LD A,META
PLAIN:  RET""" if rc else """        CP 255
        RET NZ
        LD A,PORT
        LD (POST+1),A
        LD A,META
        RET"""
# RC selector formation leaves the page high bit in carry (POP AF).
mask='AND 127' if rc else 'NOP'
edit('dispatch.mac','TEMPLATE:',f"""TEMPLATE:
        DS 02000H-$,0
PIN:    LD HL,MBUF+{128-units//8}
        LD (HL),128
        INC HL
        LD B,7
PLOOP:  LD (HL),255
        INC HL
        DJNZ PLOOP
        LD (HL),1
        LD BC,63
        LD DE,MBUF
        CALL WREC
        LD HL,MBUF
        CALL ZERO
        LD A,62
        RET
PAGESEL:
{sel}
GETP:   CALL LOCALP
        JP NZ,NORMALR
        JR LOCALIO
PUTP:   CALL LOCALP
        JP NZ,NORMALW
        EX DE,HL
LOCALIO: LD BC,128
        LDIR
        OR A
        RET
LOCALP: LD A,B
        CP 255
        RET NZ
        LD A,C
        {mask}
        LD H,A
        LD L,0
        SRL H
        RR L
        {'BIT 7,C' if rc else 'XOR A'}
        {'JR NZ,OKP' if rc else 'RET'}
        {'OR 1' if rc else ''}
        {'RET' if rc else ''}
OKP:    XOR A
        RET
""")
edit('gen.py',"data=data[:sym['DATA0']", """helper=data[0x2000-1024:-1]
 assert 0<len(helper)<=128
 print('shared helper',len(helper),'max',%d,flush=True)
 data=data[:sym['TEMPLATE']-1024]+bytes(1)
 data=data[:sym['DATA0']"""%maximum)
edit('gen.py','LD BC,{len(data)+100}', '''LD BC,{len(data)+100}
        LDIR
        LD DE,02000H
        LD BC,{len(helper)}''')
edit('gen.py',"Path('fdf.bin').read_bytes()+data","Path('fdf.bin').read_bytes()+data+helper")
# With no objects or dynamic pages, the first extent page can cover both runs.
import os
if os.getenv('SCAN')=='1':
    if rc: edit('dispatch.mac','MASKS: DB','        DS 8,0\nMASKS: DB')
else:
    edit('dispatch.mac','MXHAVE: LD (MXCAP),DE',f'''MXHAVE: LD (MXCAP),DE
        LD HL,(FREEU)
        LD BC,{65472-reserved}
        OR A
        SBC HL,BC
        JR NZ,NOTEMPTY
        CALL MXSLOT
        JP C,MXZERO
        JP MXALL
NOTEMPTY:''')
# Separate public-client stress pass. Leave parent timing markers to WIDE.
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
import struct
rows=[]
def emit(op,error=0,v=0,a=0,b=0,n=0):
    rows.append('        DB '+','.join(map(str,struct.pack('<BBBIII',op,error,v,a,b,n))))
lent=(units-reserved)*128
base=maximum-lent-128
emit(0,n=128)
emit(254)
emit(0,1,n=maximum-127)
emit(0,n=maximum-128)
emit(4,v=31,a=base-128,n=lent+128)
emit(4,v=44,a=base+768,n=128)
emit(5,a=base+768,b=base+896,n=128)
emit(2,v=44,a=base+896,n=128)
emit(5,a=base+896,b=base-128,n=128)
emit(2,v=44,a=base-128,n=128)
emit(4,1,v=99,a=maximum-129,n=2)
emit(2,v=31,a=maximum-129,n=1)
for i in range(units-reserved):
    emit(4,v=i+1,a=base+128*i,n=128)
for i in range(units-reserved):
    emit(2,v=i+1,a=base+128*i,n=128)
emit(1)
emit(254)
emit(1)
emit(255)
s=P('wide.mac').read_text().split('TABLE:\n')[0].replace('MMS WIDE','MMS SHARE').replace('OUT (115),A','NOP')
s+='TABLE:\n'+'\n'.join(rows)+'\n        END\n'
P('share.mac').write_text(s)
with TemporaryDirectory() as td:
    P('share.bin').write_bytes(assemble(P(td),'z80asm','share',s,256)[0])
edit('run.py'," put(b'AUDIT   COM',audit)"," put(b'AUDIT   COM',audit)\n put(b'SHARE   COM',Path('share.bin').read_bytes())")
edit('run.py',"  run('audit','RECLAIM OK')","""  run('share','MMS SHARE (PASS|FAIL)')
  assert b'MMS SHARE PASS' in t.data
  run('audit','RECLAIM OK')""")
# Direct physical inspection of the two donated runs after release, outside MMS.
edit('audit.mac','HOME:   LD A,',f"""        LD A,{slot}
        OUT ({port}),A
        LD HL,0
        LD D,1
        LD C,{units-reserved}
NEXTREC: LD B,128
BYTECHK: LD A,(HL)
        CP D
        JR NZ,HOME
        INC HL
        DJNZ BYTECHK
        INC D
        LD A,D
        CP 8
        JR NZ,CONT
        LD HL,02080H
CONT:   DEC C
        JR NZ,NEXTREC
HOME:   LD A,""")
# Require refusal when two consecutive object bytes straddle the service hole.
edit('hi.mac','        LD HL,'+str(maximum%65536-256),f"""        LD HL,3342
        LD (0ADF9H),HL
        LD HL,{(maximum-lent+128+895)%65536}
        LD (0ADFFH),HL
        LD HL,127
        LD (0AE01H),HL
        LD HL,2
        LD (0AE03H),HL
        LD DE,0ADF9H
        LD C,190
        CALL 5
        OR A
        JP Z,FAILHI
        LD HL,{maximum%65536-256}""")
edit('run.py','31 counter','32 counter')
