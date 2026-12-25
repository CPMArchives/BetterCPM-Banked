from pathlib import Path as P
import sys
v,m=sys.argv[1:]
f=m=='F'
n=2 if f else (3 if m=='G24' else 4)
stride=6+n
top=0x1ee0-(254 if f else 0)
slots=(top-4096)//(7+stride)
s=P('services.mac').read_text()
d=P('dispatch.mac').read_text()
g=P('gen.py').read_text()
# Only the service layer changes. Leave six bytes of guard for extent rounding.
assert m in ('F','G24','G') and v in ('cp','rc')
# 8*x, 9*x or 10*x in HL. The 9*x variant saves x before doubling.
pair='        LD D,H\n        LD E,L\n'
double='        ADD HL,HL\n'
product=(pair+double*3 if n==3 else double+pair+double*2)
if not f: product+='        ADD HL,DE\n'
s=s[:s.index('PTR:')]+'''PTR:    LD L,A
        LD H,0
'''+product+f'''        EX DE,HL
        LD HL,{top}
        OR A
        SBC HL,DE
        RET
BOUND:  JP CHECKBOUND
'''+s[s.index('LOCATE:'):]
s=s.replace('TRANSFER: CALL QUERY','TRANSFER: CALL XCHECK')
d=d.replace('FIND:   LD A,(WIDTH)','FIND:   LD A,(OWNER)\n        CALL READY\n        RET C\n        LD A,(WIDTH)')
d=d.replace('INC A\n        JP Z,ERROR\n        LD (WIDTH)',f'CP {slots}\n        JP NC,ERROR\n        INC A\n        LD (WIDTH)')
d=d[:d.index('CHECKGEN:')]+'''CHECKBOUND: LD A,(WIDTH)
        CALL PTR
        LD DE,6
        OR A
        SBC HL,DE
        JP KA
XCHECK: CALL QUERY
        RET C
        LD A,(NEWHO)
        CALL VALIDID
        RET C
        INC A
        JP READY
; Translate the caller's serial into private kernel slot(s).
CHECKGEN: LD A,C
        OR A
        RET Z
        CP 8
        JR Z,NONE
        CP 10
        JR Z,NONE
        CP 11
        JR Z,NONE
        CP 5
        JR NZ,PRIMARY
        LD HL,0AA34H
        CALL LOOK
        RET C
        LD (DEST),A
PRIMARY: LD HL,0AA30H
        CALL LOOK
        RET C
        LD (OBJECT),A
        LD B,A
NONE:   OR A
        RET
LOOK:   LD A,(WIDTH)
        PUSH BC
        LD B,A
        LD IX,01ED9H
SCAN:   LD A,(IX+0)
        AND 127
        JR Z,SKIP
        LD D,A
        LD A,(OWNER)
        CP D
        JR NZ,SKIP
        PUSH HL
'''+''.join(f'''        LD A,(HL)
        CP (IX+{j})
        JR NZ,MISS
        INC HL
''' for j in [1,*range(7,6+n)])+'''        POP HL
        LD A,(WIDTH)
        SUB B
        INC A
        POP BC
        OR A
        RET
MISS:   POP HL
SKIP:   LD DE,-7
        ADD IX,DE
        DJNZ SCAN
        POP BC
        SCF
        RET
LASTID: DB 0
READY:  '''+('''LD L,A
        LD H,0
        ADD HL,HL
        LD DE,01DE0H
        ADD HL,DE
''' if f else '''LD HL,HISTORY
''')+f'''        LD (COUNTER),HL
        LD B,{n}
FULL:   LD A,(HL)
        INC A
        JR NZ,OKSER
        INC HL
        DJNZ FULL
        SCF
        RET
OKSER:  OR A
        RET
COUNTER: DW 0
STAMP:  PUSH AF
        LD HL,(COUNTER)
UP:     INC (HL)
        INC HL
        JR Z,UP
        LD HL,(COUNTER)
        LD DE,0AA38H
'''+''.join(f'''        LD A,(HL)
        LD (IX+{j}),A
        LD (DE),A
        INC HL
        INC DE
''' for j in [1,*range(7,6+n)])+'''        POP AF
        OR A
        RET
HISTORY: DB 0,0,0,0
TEMPLATE:
'''
if f:
 d=d.replace('        CP 12\n        JR Z,OPEN','        CP 14\n        JR NZ,NOEXIT\n        CALL FINISHOWNER\n        JR RESTORE\nNOEXIT: CP 12\n        JR Z,OPEN')
 d=d.replace('CHECKGEN: LD A,C','CHECKGEN: LD A,C\n        CP 14\n        JR Z,NONE')
 d=d.replace('HISTORY: DB','''FINISHOWNER: CALL FREEALL
        RET C
        LD A,(OWNER)
        CALL READY
        LD HL,(COUNTER)
        XOR A
        LD (HL),A
        INC HL
        LD (HL),A
        RET
HISTORY: DB''')
def stridefix(t):
 return t.replace('01ED9H',str(top-stride)).replace('LD DE,-7','LD DE,-'+str(stride))
P('services.mac').write_text(stridefix(s))
P('dispatch.mac').write_text(stridefix(d))
g=g.replace('01E00H',str(top-32*stride)).replace('01E01H',str(top-32*stride+1)).replace('LD BC,223',f'LD BC,{0x1ee0-top+32*stride-1}')
g=g.replace('  data,sym=assemble','  Path(name+".mac").write_text(text+"\\n        END\\n")\n  data,sym=assemble')
if v=='cp':
 g=g.replace('0x68a','0x71b').replace('0xe8a','0xf1b')
 P('cp.mac').write_text(P('cp.mac').read_text().replace('0E8AH','0F1BH'))
else:
 p=P('run.py')
 p.write_text(p.read_text().replace('0x4dd2-rc','0x4dd2-2*rc'))
g=g[:g.index('  text+=f\'\'\'COMMON:')]+'''  text+=f"""COMMON: LD B,A
        LD DE,{packet}
        LD HL,{sym['DISPATCH']}
        CALL {gate}
        LD A,B
        RET
IMAGE:  DB 0"""
  body,sy=asm(name,text,0x100)
  return body[:-1]+blob
 def guest(file):
  return Path(file+'.mac').read_text().replace('@history',str(sym['HISTORY']))
 p=client('install',guest('start'),install)
 q=client('verify',guest('bench'))
 r=client('endtest',guest('edge'))
 print('bank',len(data),'overlay',len(code),'install',len(p),'client',len(q),flush=True)
 return p,q,r
'''
P('gen.py').write_text(g)
P('start.mac').write_text('        NOP\n')
P('bench.mac').write_text('        NOP\n')
P('edge.mac').write_text('        NOP\n')
if n==3:
 p=P('dispatch.mac')
 p.write_text(p.read_text().replace('HISTORY: DB 0,0,0,0','HISTORY: DB 0,0,0'))
 p=P('gen.py')
 p.write_text(p.read_text().replace('0x71b','0x704').replace('0xf1b','0xf04'))
 if v=='cp':
  p=P('cp.mac')
  p.write_text(p.read_text().replace('0F1BH','0F04H'))
p=P('run.py')
p.write_text(p.read_text().replace("shutil.copyfile(lab/'Banked-USB.img',w/'usb.img')","__import__('subprocess').run(['cp','--sparse=always',lab/'Banked-USB.img',w/'usb.img'],check=True)"))
