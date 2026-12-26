from pathlib import Path as P
p=P('run.py')
s=p.read_text()
a=s.index(' for selector in range(2,25):')
b=s.index(' assert len(sw)==768',a)
s=s[:a]+''' for selector in range(2,25):
  n=min(selector,17)
  start=0xa9+5*(n-2) if n<7 else 0xdd+5*(n-7) if n<13 else 0x102+6*(n-13)
  pos=3*(selector+1)
  assert sw[pos]==195
  old=int.from_bytes(sw[pos+1:pos+3],'little')-0xfd00
  assert a[0x5f00+old:0x5f03+old]==bytes([217,6,selector])
  putat(pos+1,(0xfd00+start).to_bytes(2,'little'))
  jump=bytes([24,(0x86-start-5)&255]) if n<13 else bytes.fromhex('c386fd')
  putat(start,bytes([217,6,n])+jump)
 putat(0x78,bytes.fromhex('c3fdfd'))
 putat(0xfd,bytes.fromhex('d906861884'))
 # Push AF and HL. Cursor at FDC6. Last entry is a discard location.
 isr=bytes.fromhex('f5e52137fddb81777dfe4728043c32c6fde1f1fbed4d')
 assert len(isr)==22
 putat(0xc3,isr)
''' +s[b:]
p.write_text(s)
p=P('dispatch.mac')
s=p.read_text().replace('0FDE0H','0FDC6H').replace('0FE00H','0FD36H')
s=s.replace('        SUB 1\n        OR A\n        JR Z,FLUSHED','        SUB 37H\n        OR A\n        JR Z,FLUSHED')
# Save FD37h..FD47h including the sink byte. Arm after
# the original stack save.
a=s.index('TAKEIRQ:')
b=s.index('TEMPLATE:',a)
s=s[:a]+'''TAKEIRQ:LD A,1
        LD (ARMED),A
        JP LEND
'''+s[b:]
s=s.replace('        JP DISPATCH\nUNBORROW:', '        JP ROUTEIRQ\nUNBORROW:')
s=s.replace('GIVEIRQ:DI','''ROUTEIRQ:
        LD A,(ARMED)
        OR A
        JP Z,DISPATCH
        EXX
        LD HL,0FD37H
        LD DE,KEEP
        LD BC,17
        LDIR
        EXX
        LD A,I
        LD (OLDI),A
        LD A,37H
        LD (0FDC6H),A
        LD A,0FDH
        LD I,A
        IM 2
        EI
        JP DISPATCH
KEEP:   DS 17,0
GIVEIRQ:DI''')
s=s.replace('FLUSHED:XOR A','''FLUSHED:LD HL,KEEP
        LD DE,0FD37H
        LD BC,17
        LDIR
        XOR A''')
p.write_text(s)
