from pathlib import Path as P
import os,sys,subprocess
rc=sys.argv[1]=='rc'
p=P('dispatch.mac')
s=p.read_text()
# Keep linked offsets outside this code invariant.
s=s.replace('        EI\n        JP LEND','        JP TAKEIRQ\n        NOP')
s=s.replace('PUBLICEND:\n        CALL REGS\n        CALL UNBORROW','PUBLICEND:\n        CALL REGS\n        CALL GIVEIRQ')
s=s.replace('        JP DISPATCH\nUNBORROW:', '        JP STARTIRQ\nUNBORROW:')
assert all(k in s for k in ['JP TAKEIRQ','CALL GIVEIRQ','JP STARTIRQ'])
# Extra loan is needed only for interruptible operations.
vec='0FD78H' if rc else '0FDFFH'
pre='' if rc else '''        LD HL,(0FDFFH)
        LD (OLDV),HL
'''
post='' if rc else '''        LD HL,(OLDV)
        LD (0FDFFH),HL
'''
code=f'''
        DS 01E07H-$,0
TAKEIRQ:EXX
        LD HL,0FD10H
        LD DE,EXTRA
        LD BC,64
        CALL FAST128
        LD A,1
        LD (ARMED),A
        EXX
        JP LEND
STARTIRQ:
        LD SP,0FD80H
        LD A,(ARMED)
        OR A
        JP Z,DISPATCH
        LD SP,0FD78H
        EXX
{pre}        LD HL,ISR
        LD DE,0FD10H
        LD BC,ISRSTOP-ISR
        LDIR
        LD HL,0FD10H
        LD ({vec}),HL
        XOR A
        LD (0FD37H),A
        LD A,I
        LD (OLDI),A
        LD A,0FDH
        LD I,A
        IM 2
        EXX
        EI
        JP DISPATCH
GIVEIRQ:DI
        PUSH AF
        LD A,(ARMED)
        OR A
        JR Z,OUTIRQ
        IM 1
        LD A,(OLDI)
        LD I,A
        EXX
{post}        LD HL,0FD37H
        LD A,(HL)
        OR A
        JR Z,FLUSHED
        LD B,A
FLUSH:  INC HL
        LD A,(HL)
        OUT (115),A
        DJNZ FLUSH
FLUSHED:XOR A
        LD (ARMED),A
        EXX
        POP AF
        POP HL
        LD SP,BACKUP+70
        EXX
        LD HL,EXTRA
        LD DE,0FD10H
        LD BC,64
        CALL FAST128
        JP UNREST
OUTIRQ: POP AF
        JP UNBORROW
ISR:    PUSH AF
        PUSH HL
POLLIN: IN A,({128 if rc else 0})
        AND 1
        JR Z,ENDIRQ
        IN A,({129 if rc else 1})
        LD HL,0FD37H
        BIT 4,(HL)
        JR NZ,POLLIN
        INC (HL)
        PUSH AF
        LD A,(HL)
        ADD A,37H
        LD L,A
        POP AF
        LD (HL),A
        LD A,188
        OUT (115),A
        JR POLLIN
ENDIRQ: POP HL
        POP AF
        EI
        RETI
ISRSTOP:
ARMED:  DB 0
OLDI:   DB 0
OLDV:   DW 0
EXTRA:  DS 64,0
IRQLIMIT:
'''
# Preserve the reserved 32-byte gap. Split the image across existing padding.
def extract(first,last):
    global code
    a=code.index(first)
    b=code.index(last,a)
    part=code[a:b]
    code=code[:a]+code[b:]
    return part
take=extract('TAKEIRQ:', 'STARTIRQ:')
s=s.replace('\nTEMPLATE:', '\n'+take+'TEMPLATE:')
pad=extract('ARMED:', 'EXTRA:')+extract('OUTIRQ:', 'ISR:')
q=P('prefix.mac')
q.write_text(q.read_text().replace('        DS 0400H-$,0',pad+'        DS 0400H-$,0'))
code=code.replace('JR Z,OUTIRQ','JP Z,OUTIRQ').replace('STARTIRQ:\n        LD SP,0FD80H','STARTIRQ:')
s=s.replace('        LD DE,0FD50H\n        LD HL,BACKUP','UNREST: LD DE,0FD50H\n        LD HL,BACKUP')
s=s.replace('        DS 02000H-$,0',code+'        DS 02000H-$,0')
p.write_text(s)
g=P('gen.py')
src=g.read_text().replace(' helper=data[',""" irq=data[0x1e07-1024:sym['IRQLIMIT']-1024]
 print('irq banked size',len(irq),'end',hex(sym['IRQLIMIT']),flush=True)
 assert sym['IRQLIMIT']<=0x1ee0 and sym['ISRSTOP']-sym['ISR']<=39
 helper=data[""",1)
src=src.replace('        LD HL,(TLEN)\n','''        LD HL,IRQT
        LD DE,01E07H
        LD BC,{len(irq)}
        LDIR
        LD HL,(TLEN)
''',1).replace("RES:    DB 0", "IRQT:   DS {len(irq)},0\nRES:    DB 0")
src=src.replace(" install=install[:-1]",''' assert lsym["RES"]-lsym["IRQT"]==len(irq)
 install=install[:lsym["IRQT"]-0xc000]+irq+install[-1:]
 install=install[:-1]''')
g.write_text(src)
p=P('wide.mac')
s=p.read_text()
s=s[:s.index('        XOR A')]+s[s.index('        LD A,1\n        LD (0B820H)'):]
s=s[:s.index('ISR:')]+s[s.index('NATIVE:'):]
s=s.replace('CALL DRAIN','CALL NATIVE').replace('        IM 1\n        LD A,(OLDI)\n        LD I,A','')
# Compare previous TPA bridge workspace and common bytes across marked calls.
s=s.replace('        LD (MARK),A','''        LD (MARK),A
        CALL SNAP
        LD A,(MARK)''').replace('        CALL NATIVE','        CALL COMPARE\n        CALL NATIVE')
s=s.replace('NATIVE: LD C,11','''SNAP:   LD HL,0FD10H
        LD DE,0B400H
        LD BC,112
        LDIR
        LD HL,(0FDFFH)
        LD (0B470H),HL
        LD HL,0B000H
        LD DE,0B480H
        LD BC,0300H
        LDIR
        RET
COMPARE:LD HL,0FD10H
        LD DE,0B400H
        LD BC,112
        CALL SAME
        LD HL,0FDFFH
        LD BC,2
        CALL SAME
        LD HL,0B000H
        LD DE,0B480H
        LD BC,0300H
        CALL SAME
        LD A,245
        OUT (115),A
        RET
SAME:   LD A,(DE)
        CP (HL)
        JR Z,MATCHED
        LD A,246
        OUT (115),A
MATCHED:INC HL
        INC DE
        DEC BC
        LD A,B
        OR C
        JR NZ,SAME
        RET
NATIVE: LD C,11''')
s=s.replace('SNAP:   LD HL,0FD10H','''SNAP:   LD A,I
        LD (SAVEDI),A
        LD HL,0FD10H''').replace('COMPARE:LD HL,0FD10H','''SAVEDI: DB 0
COMPARE:LD A,I
        LD HL,SAVEDI
        CP (HL)
        JR Z,CHECKLOAN
        LD A,247
        OUT (115),A
CHECKLOAN:LD HL,0FD10H''')
if os.getenv('BADSNAP'):
    s=s.replace('CHECKLOAN:LD HL,0FD10H','''CHECKLOAN:LD HL,0B400H
        INC (HL)
        LD HL,0FD10H''')
p.write_text(s.replace('JR FAIL','JP FAIL'))
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
