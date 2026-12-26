from pathlib import Path as P
p=P('run.py')
s=p.read_text()
patch=""" # RC application page only. All offsets relative to FD00h.
 sw=bytearray(a[0x5f00:0x6200])
 def putat(i,data):
  assert 0<=i<=768-len(data)
  sw[i:i+len(data)]=data
 assert sw[:3]==bytes.fromhex('c39afd') and sw[120:126]==bytes.fromhex('d90686c386fd')
 assert a[0x8380+0x4260:0x8380+0x4266]==bytes.fromhex('d602fe0f3052')
 assert a[0x8380+0x42b8:0x8380+0x42be]==bytes.fromhex('2100003effc9')
 for selector in range(2,25):
  idx=min(selector,17)-2
  start=0xa9+3*idx+(5 if idx>=8 else 0)
  pos=3*(selector+1)
  assert sw[pos]==195
  old=int.from_bytes(sw[pos+1:pos+3],'little')-0xfd00
  assert sw[old:old+3]==bytes([217,6,selector])
  putat(pos+1,bytes([start,253]))
  putat(start,bytes.fromhex('cdf3fd'))
  assert 2+((start+3-0xac)-(5 if start>=0xc6 else 0))//3==min(selector,17)
 putat(0x78,bytes.fromhex('c3fdfd'))
 putat(0xc3,bytes.fromhex('f51818'))
 # EXX, pop stub return, exchange AF, choose first or second run of slots
 putat(0xf3,bytes.fromhex('d9e1087dfec238191815'))
 putat(0xfd,bytes.fromhex('d9c37bfd'))
 putat(0x7b,bytes.fromhex('06861807'))
 putat(0x101,bytes(17))
 # SUB 5 / SUB A0h / LD B,H / INC B / SUB 3 / JR NC / EX AF / JP FD86
 putat(0x112,bytes.fromhex('d605d6a04404d60330fb08c386fd'))
 # ACIA only. Drop excess bytes after 16.
 isr=bytes.fromhex('e52101fedb81777dfe1128043c32e0fde1f1fbed4d')
 assert len(isr)==21
 putat(0xde,isr)
 assert len(sw)==768
 a[0x5f00:0x6200]=sw
 Path('switch.bin').write_bytes(sw)
"""
p.write_text(s.replace(' from gen import build_clients',patch+' from gen import build_clients'))
p=P('dispatch.mac')
s=p.read_text()
s=s[:s.index('TAKEIRQ:')]+'''TAKEIRQ:LD A,1
        LD (ARMED),A
        LD A,I
        LD (OLDI),A
        LD A,1
        LD (0FDE0H),A
        LD A,0FDH
        LD I,A
        IM 2
        EI
        JP LEND
'''+s[s.index('TEMPLATE:'):]
s=s[:s.index('STARTIRQ:')]+s[s.index('GIVEIRQ:'):]
s=s.replace('        LD HL,0FD37H\n        LD A,(HL)','''        LD HL,0FE00H
        LD A,(0FDE0H)
        SUB 1''')
s=s[:s.index('        POP HL\n        LD SP,BACKUP+70',s.index('FLUSHED:'))]+'''        JP UNBORROW
'''+s[s.index('IRQLIMIT:'):]
s=s.replace('        LD SP,0FD80H\n        JP STARTIRQ','        LD SP,0FD78H\n        JP DISPATCH').replace('0FD50H','0FD48H')
p.write_text(s)
p=P('gen.py')
p.write_text(p.read_text().replace(" and sym['ISRSTOP']-sym['ISR']<=39",""))

import subprocess
p=P('wide.mac')
s=p.read_text().replace('        LD SP,0B000H','''        LD SP,0B000H
        CALL CHECKV''')
s=s.replace('OLDI:   DB 0','''OLDI:   DB 0
CHECKV: LD HL,(0FD86H)
        LD (RESTV+1),HL
        LD A,(0FD88H)
        LD (RESTB+1),A
        LD A,0C3H
        LD (0FD86H),A
        LD HL,TRAPV
        LD (0FD87H),HL
'''+''.join(f'        CALL 0{0xfd03+3*n:X}H\n        CP {min(n,17)}\n        JP NZ,BADV\n' for n in range(2,25))+'''
        CALL 0FD78H
        CP 134
        JR NZ,BADV
        LD A,242
        JR RESTV
BADV:   LD A,243
RESTV:  LD HL,0
        LD (0FD86H),HL
        OUT (115),A
RESTB:  LD A,0
        LD (0FD88H),A
        RET
TRAPV:  LD A,B
        ADD A,210
        OUT (115),A
        LD A,B
        EXX
        RET''')
assert 'TRAPV:' in s
p.write_text(s)
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
