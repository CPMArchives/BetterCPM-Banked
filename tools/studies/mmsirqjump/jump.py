from pathlib import Path as P
import os,sys,subprocess
rc=sys.argv[1]=='rc'
if rc and not os.getenv('CONTROL'):
 p=P('run.py')
 s=p.read_text()
 a=s.index(' for selector in range(2,25):')
 b=s.index(' assert len(sw)==768',a)
 s=s[:a]+''' for selector in range(2,25):
  n=min(selector,17)
  start=0xa9+4*(n-2) if n<8 else 0xd9+4*(n-8) if n<17 else 0x112
  pos=3*(selector+1)
  assert sw[pos]==195
  old=int.from_bytes(sw[pos+1:pos+3],'little')-0xfd00
  assert a[0x5f00+old:0x5f03+old]==bytes([217,6,selector])
  putat(pos+1,(0xfd00+start).to_bytes(2,'little'))
  disp=0x116-start-4
  assert -128<=disp<=127
  putat(start,bytes([62,n,24,disp&255]))
 putat(0x116,bytes.fromhex('d947c386fd'))
 putat(0x78,bytes.fromhex('c3fdfd'))
 putat(0xfd,bytes.fromhex('d9c37bfd'))
 putat(0x7b,bytes.fromhex('06861807'))
 putat(0x101,bytes(17))
 isr=bytes.fromhex('f5e52101fedb81777dfe1128043c32c6fde1f1fbed4d')
 assert len(isr)==22
 putat(0xc3,isr)
''' +s[b:]
 p.write_text(s)
 p=P('dispatch.mac')
 p.write_text(p.read_text().replace('0FDE0H','0FDC6H'))
p=P('wide.mac')
s=p.read_text()
if rc:
 s=s[:s.index('CHECKV:')]+s[s.index('MARK:   DB'):]
else:
 s=s.replace('        LD SP,0B000H','        LD SP,0B000H\n        CALL CHECKV')
gate=0xfd86 if rc else 0xfef9
test=f'''
CHECKV: LD HL,(0{gate:X}H)
        LD (RESTV+1),HL
        LD A,(0{gate+2:X}H)
        LD (RESTB+1),A
        LD A,0C3H
        LD (0{gate:X}H),A
        LD HL,TRAPV
        LD (0{gate+1:X}H),HL
        LD (SPSAVE+1),SP
        LD HL,STOPS
SETUPV: LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD (NEXTSP+1),HL
        LD A,D
        OR E
        JP Z,RESTV
        LD (STACKV+1),DE
        EX DE,HL
        LD DE,-4
        ADD HL,DE
        LD (PLANT+1),HL
        LD (OBS+1),HL
        LD HL,0FD09H
        LD (VECT+1),HL
        LD A,2
        LD (NUMBER),A
TRYV:   LD HL,0A55AH
PLANT:  LD (0),HL
STACKV: LD SP,0
        LD BC,01234H
        LD DE,05678H
        LD HL,09ABCH
        LD A,0D5H
        SCF
VECT:   CALL 0FD09H
        LD (AFTER),SP
        LD (BCOUT),BC
        LD (DEOUT),DE
        LD (HLOUT),HL
        LD HL,(STACKV+1)
        LD DE,(AFTER)
        OR A
        SBC HL,DE
        JP NZ,BADV
        LD HL,(BCOUT)
        LD DE,01234H
        OR A
        SBC HL,DE
        JP NZ,BADV
        LD HL,(DEOUT)
        LD DE,05678H
        OR A
        SBC HL,DE
        JP NZ,BADV
        LD HL,(HLOUT)
        LD DE,09ABCH
        OR A
        SBC HL,DE
        JP NZ,BADV
        LD A,(NUMBER)
        CP 17
        JR C,SMALL
        CP 25
        LD A,17
        JR C,SMALL
        LD A,134
SMALL:  LD B,A
        LD A,(RECEIVED)
        CP B
        JP NZ,BADV
OBS:    LD HL,(0)
        LD DE,0A55AH
        OR A
        SBC HL,DE
        LD A,241
        JR Z,NOTE
        LD A,240
NOTE:   OUT (115),A
        LD A,(AIN)
        CP 0D5H
        LD A,232
        JR Z,AREC
        LD A,233
AREC:   OUT (115),A
        LD HL,(VECT+1)
        LD DE,3
        ADD HL,DE
        LD A,(NUMBER)
        INC A
        LD (NUMBER),A
        CP 25
        JR C,AGAINV
        {'LD HL,0FD78H' if rc else 'JR NEXTSP'}
        JR Z,AGAINV
NEXTSP: LD HL,0
        JP SETUPV
AGAINV: LD (VECT+1),HL
        JP TRYV
BADV:   LD A,243
        OUT (115),A
RESTV:  LD HL,0
        LD (0{gate:X}H),HL
RESTB:  LD A,0
        LD (0{gate+2:X}H),A
SPSAVE: LD SP,0
        LD A,242
        OUT (115),A
        RET
TRAPV:  LD (AIN),A
        {'LD A,B' if rc else 'NOP'}
        LD (RECEIVED),A
        {'EXX' if rc else 'NOP'}
        RET
STOPS:  DW 07FFFH,08000H,08001H,08002H,08FFFH,09000H,09001H,09002H,0FCFFH,0FD00H,0
NUMBER: DB 0
AIN:    DB 0
RECEIVED:DB 0
AFTER:  DW 0
BCOUT:  DW 0
DEOUT:  DW 0
HLOUT:  DW 0
'''
p.write_text(s.replace('MARK:   DB',test+'MARK:   DB'))
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
