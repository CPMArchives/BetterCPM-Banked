from pathlib import Path as P
import sys,os
rc=sys.argv[1]=='rc'
slot=0xfd53 if rc else 0xfffc
sp=0xfbfd if rc else 0xff0b
fin=0xfd94 if rc else 0xfff5
g=P('gen.py')
s=g.read_text()
a=s.index('        LD HL,('+str(sp)+')',s.index('PATCH:'))
b=s.index("        LD HL,{sym['API']}",a)
s=s[:a]+f'''        EXX
        LD HL,({sp})
        EXX
        LD HL,{slot}
        LD ({sp}),HL
'''+s[b:]
s=s.replace('        LD HL,0C99FH',f'''        LD HL,{{gate}}
        LD ({slot}),HL
        LD HL,0C99FH''').replace('minimum<=127','minimum<=384')
g.write_text(s)
d=P('dispatch.mac')
s=d.read_text()
a=s.index('OPEN:'); b=s.index('        CALL CHECKR',a)
s=s[:a]+'''OPEN:   JP CHKMAP
MAPOK:
'''+s[b:]
s=s.replace('        LD HL,API\n        JP GATE','        LD HL,MAPPED\n        JP GATE')
s=s.replace('API:            LD (SIX+2),IX','RUNAPI: LD (SIX+2),IX')
s=s.replace('APPLY:  CALL REGS','APPLY:  CALL REGS\n        CALL UNBORROW\n        LD SP,(SAVED)')
a=s.index('PUBLICEND:');b=s.index('        LD HL,'+str(fin),a)
s=s[:a]+'''PUBLICEND:
        CALL REGS
        CALL UNBORROW
        LD SP,(SAVED)
'''+s[b:]
s+="""
MAPPED: LD (SAVED),SP
        JR BORROW
API:    EXX
        LD (SAVED),HL
        EXX
BORROW: LD SP,0FD80H
        EXX
        LD HL,0FD20H
        LD DE,BACKUP
        LD BC,96
        LDIR
        EXX
        JP RUNAPI
UNBORROW:
        DI
        POP HL
        EXX
        LD DE,0FD20H
        LD HL,BACKUP
        LD BC,96
        LDIR
        EXX
        JP (HL)
CHKMAP: LD HL,(SAVED)
        LD A,H
        CP 091H
        JP C,INVALID
        CP 0FDH
        JP NC,INVALID
        INC HL
        LD A,(HL)
        CP 090H
        JP C,INVALID
        CP 0FDH
        JP NC,INVALID
        JP MAPOK
SAVED:  DW 0
BACKUP: DS 96,0
"""
d.write_text(s)
# Use a real linked tail. TAIL drives only the independent client expectations.
g.write_text(g.read_text().replace("extra=int(__import__('os').environ.get('TAIL','0'))","extra=0\n assert 256<minimum<=384"))
if os.getenv('SPGRID'):
    assert os.getenv('QUICK')
    d.write_text(d.read_text().replace('LD A,(0B820H)','LD A,(SESSIONX)'))
    P('preserve.py').write_bytes(P('../../mmsstack/sweep.py').read_bytes())
    r=P('run.py')
    r.write_text(r.read_text().replace('PRES (OK|FAIL|MASKED)','MMS SWEEP (OK|FAIL)').replace('PRES FAIL','MMS SWEEP FAIL'))
if os.getenv('MAPGRID'):
    p=P('preserve.py')
    marker="    stage('F')"
    assert p.read_text().count(marker)==1
    p.write_text(p.read_text().replace(marker,marker+"""
    for top in (0x102,0x4001,0x8001,0x8002,0x8102,0x9101,0x9102,0xf000,0xfd00):
        emit(f"LD A,{49+[0x102,0x4001,0x8001,0x8002,0x8102,0x9101,0x9102,0xf000,0xfd00].index(top)}|LD (FAILMSG+9),A")
        req(13)
        emit(f'LD SP,{top}|LD DE,Q|LD C,190|CALL 5|OR A')
        if top<0x9102:
            emit('JP Z,FAIL')
        else:
            emit('JP NZ,FAIL|LD A,85|LD (FAILMSG+9),A|LD BC,3774|LD DE,0|CALL 0FD00H|OR A|JP NZ,FAIL|LD A,83|LD (FAILMSG+9),A')
        emit(f'LD HL,{top}|OR A|SBC HL,SP|LD SP,0F000H|JP NZ,FAIL')
    # Execute CALL 5 in low memory with a high SP. A successful mapping would hide RET.
    emit("LD A,57|LD (FAILMSG+9),A")
    req(13)
    emit('LD HL,05CDH|LD (02000H),HL|LD HL,0C900H|LD (02002H),HL|LD DE,Q|LD C,190|CALL 02000H|OR A|JP Z,FAIL')
"""))
