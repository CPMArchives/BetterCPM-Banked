from pathlib import Path
import sys
v=sys.argv[1]
def span(s,a,b,t):
 i=s.index(a)
 return s[:i]+t+s[s.index(b,i):]
p=Path('core.mac')
s=p.read_text()
s=span(s,'ALLOC:  DEC A','        LD (OWN),A','''ALLOC:  LD (CEILING+1),HL
        LD A,127
''')
s=span(s,'        LD DE,(LIMIT)\n        DB 03EH','        LD B,H','''        EX DE,HL
        LD HL,(LIMIT)
CEILING: LD BC,01E00H
        OR A
        SBC HL,BC
        JR NC,FAIL
        ADD HL,BC
        OR A
        SBC HL,DE
''')
p.write_text(s)
p=Path('services.mac')
s=span(p.read_text(),'        LD IX,TABLE','VALIDID:', '''        JP FIND
ERROR:  SCF
        RET
''')
s=span(s,'QUERY:  DEC A','ACCESS:', 'QUERY:  JP LOCATE\n')
s=s.replace('LD A,127\n        JP 05603H','JP BOUND')
s=s.replace('LD (IX+0),0\n        RET','LD (IX+0),0\n        JP TRIM')
s=s.replace('LD IX,TABLE','LD IX,01ED9H').replace('LD HL,TABLE','LD HL,01ED9H')
s=s.replace('LD B,32','LD A,(WIDTH)\n        LD B,A').replace('LD DE,7\n','LD DE,-7\n')
extra=Path('../growth.mac').read_text()
inside=extra[extra.index('PTR:'):extra.index('FIND:')]+extra[extra.index('LOCATE:'):extra.index('TRIM:')]
outside=extra[:extra.index('PTR:')]+extra[extra.index('FIND:'):extra.index('LOCATE:')]+extra[extra.index('TRIM:'):]
s=s.replace('DATA0:',inside+'        DS 0B82H-$\nDATA0:')
p.write_text(s)
p=Path('dispatch.mac')
p.write_text(p.read_text().replace('TEMPLATE:',outside+'TEMPLATE:'))
p=Path('gen.py')
s=p.read_text()
for orig in [0xdc6,0xdac]:
 for n in (orig,orig-2048):s=s.replace(hex(n),hex(n+90))
 for f in ['cp.mac','services.mac']:
  if Path(f).exists():
   t=Path(f)
   t.write_text(t.read_text().replace(f'0{orig:X}H',f'0{orig+90:X}H'))
if v=='dma':s=s.replace('len(data)==0x606','len(data)<=0x606').replace('data+=fast',"data=data.ljust(0x606,b'\\0')+fast")
p.write_text(s)
p=Path('suite.mac')
p.write_text(p.read_text().replace('LD A,32\n        LD (0B000H),A\nMANY','LD A,255\n        LD (0B000H),A\nMANY').replace('LD DE,65504','LD DE,65281'))
p=Path('hold.mac')
p.write_text(p.read_text().replace('LD A,31','LD A,254'))
p=Path('checkclient.mac')
p.write_text(p.read_text().replace('0FC00H','0E020H').replace('LD A,32','LD A,255')+Path('../stress.mac').read_text())
