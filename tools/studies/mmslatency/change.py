import os,sys
from pathlib import Path
mode=os.environ['MODE']
p=Path('dispatch.mac')
s=p.read_text()
g=Path('gen.py')
tail=int(os.environ["TAIL"])
g.write_text(g.read_text().replace('256<minimum<=384',f'{tail-128}<minimum<={tail}'))
if mode=='depth':
    s=s.replace('        EXX\n        JP RUNAPI','''        LD HL,0FD20H
        LD DE,0FD21H
        LD BC,95
        LD (HL),0A5H
        LDIR
        EXX
        JP RUNAPI''')
    s=s.replace('        LD DE,0FD20H\n        LD HL,BACKUP','''        EX AF,AF'
        LD HL,0FD20H
        LD B,96
SCANDEP: LD A,(HL)
        CP 0A5H
        JR NZ,HITDEP
        INC HL
        DJNZ SCANDEP
HITDEP: LD A,(MAXDEP)
        CP B
        JR NC,DEPDONE
        LD A,B
        LD (MAXDEP),A
        SRL A
        ADD A,201
        OUT (115),A
DEPDONE: EX AF,AF'
        LD DE,0FD20H
        LD HL,BACKUP''')+'\nMAXDEP: DB 0\n'
elif mode!='control':
    # Only private calls have a return address here.
    s=s.replace('        LD B,A\n        POP HL\n        PUSH AF','        LD B,A\n        PUSH AF').replace('PRIVATE:POP AF','PRIVATE:POP AF\n        POP HL')
    s=s.replace('0FD20H','0FD50H').replace('BC,96','BC,48').replace('DS 96,0','DS 48,0')
    if mode=='cache':
        a=s.index('        EXX',s.index('BORROW: LD SP'))
        b=s.index('        JP RUNAPI',a)
        s=s[:a]+s[b:]
        g.write_text(g.read_text().replace('        LD HL,0C99FH',"""        LD HL,0FD50H
        LD DE,{sym['BACKUP']}
        LD BC,48
        LDIR
        LD HL,0C99FH"""))
    else: assert mode in ('short','late','fast')
p.write_text(s)
if os.getenv('EDGE'):
    t=Path('preserve.py')
    src=t.read_text().replace("    for i in range(14):", """    emit('LD HL,0FD4EH|LD DE,0EA00H|LD BC,52|LDIR')
    req(10)
    emit('CALL GOOD|LD HL,0FD4EH|LD DE,0EA00H|LD B,52')
    text+='EDGE:   LD A,(DE)\\n'
    emit('CP (HL)|JP NZ,FAIL|INC HL|INC DE|DJNZ EDGE')
    for i in range(14):""",1)
    t.write_text(src)
if mode in ('late','fast'):
    # Keep 16 bytes clear above the copy destination for decoding and the test ISR.
    s=s.replace('BACKUP: DS 48,0','BACKUP: DS 64,0')
    s=s.replace('BORROW: LD SP,0FD80H','''BORROW: LD SP,BACKUP+64
        JP RUNAPI
LEND:''').replace('        EXX\n        JP RUNAPI','        EXX\n        LD SP,0FD80H\n        JP DISPATCH')
    a=s.index('GO:',s.index('RUNAPI:'))
    b=s.index('REFUSED:',a)
    s=s[:a]+s[a:b].replace('DISPATCH','LEND')+s[b:]
    s=s.replace('REFUSED:SCF\n        JP ENDCALL','''REFUSED:SCF
        CALL REGS
        JP RETURNX''').replace('PUBLICEND:\n        CALL REGS\n        CALL UNBORROW','PUBLICEND:\n        CALL REGS\n        CALL UNBORROW\nRETURNX:')
    p.write_text(s)
if mode=='fast':
    a=s.index('LEND:\n')
    b=s.index('CHKMAP:',a)
    chunk=s[a:b]
    assert chunk.count('LDIR')==2
    chunk=chunk.replace('LDIR','CALL FAST128').replace('        POP HL\n        EXX','        POP HL\n        LD SP,BACKUP+64\n        EXX')
    p.write_text(s[:a]+chunk+s[b:])
if os.getenv('PAIR'):
    t=Path('preserve.py')
    assert os.getenv('EDGE')
    t.write_text(t.read_text().replace('0FD4EH','0FD80H').replace('BC,52|LDIR','BC,2|LDIR').replace('LD B,52','LD B,2'))
if os.getenv('WATER'):
    assert mode=='fast' and tail==384
    fill=int(os.environ['WATER'])
    def paint(where,n):
        return f'''        LD HL,{where}
        LD B,{n}
        LD A,{fill}
PAINT{n}: LD (HL),A
        INC HL
        DJNZ PAINT{n}
'''
    def scan(where,n):
        return f'''        LD HL,{where}
        LD B,{n}
SCAN{n}: LD A,(HL)
        CP {fill}
        JR NZ,USED{n}
        INC HL
        DJNZ SCAN{n}
USED{n}: LD A,(MAX{n})
        CP B
        JR NC,DONE{n}
        LD A,B
        LD (MAX{n}),A
        LD A,{246 if n==16 else 247}
        OUT (115),A
        LD A,B
        ADD A,201
        OUT (115),A
DONE{n}:
'''
    s=p.read_text()
    s=s.replace('BORROW: LD SP,BACKUP+64','BORROW: EXX\n'+paint('BACKUP+48',16)+'        EXX\n        LD SP,BACKUP+64')
    s=s.replace('        EXX\n        LD SP,0FD80H',paint('0FD50H',48)+'        EXX\n        LD SP,0FD80H')
    s=s.replace('        LD DE,0FD50H\n        LD HL,BACKUP',"        EX AF,AF'\n"+scan('0FD50H',48)+scan('BACKUP+48',16)+"        EX AF,AF'\n        LD DE,0FD50H\n        LD HL,BACKUP")
    p.write_text(s+'\nMAX16: DB 0\nMAX48: DB 0\n')
