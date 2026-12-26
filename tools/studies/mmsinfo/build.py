"""Patch disposable study copies and assemble a separate public Z80 client."""
from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
import sys,os,struct
rc=sys.argv[1]=='rc'
split=os.environ['INFO']=='C'
n=34 if split else 30
backend=1+rc
pin=7296+max(1,(int(os.environ.get('TAIL','0'))+127)//128)*128
def edit(name,a,b):
    f=P(name)
    s=f.read_text()
    assert s.count(a)==1,a
    f.write_text(s.replace(a,b))
d='dispatch.mac'
edit(d,'11,29,2,6,14',f'11,{n},2,6,14')
edit(d,f'LIVE: DW 0\n        DB 1,255,3,{backend},128,0,0,128,0',f'''IVERSION: DW 0100H,0
LIVE:   DW 0
        DB {backend},128,0,0,128,0''')
edit(d,'INFO:   LD HL,LIVE','INFO:   LD HL,IVERSION')
edit(d,'INFOP:\n        LD BC,11','INFOP:\n        LD BC,12')
if split:
    edit(d,'''METACT: LD BC,0
        ADD HL,BC
        PUSH HL
        CALL BYTES''','''        LD BC,64
        ADD HL,BC
        PUSH HL
        CALL BYTES
METACT: LD HL,0
        LD BC,64
        OR A
        SBC HL,BC
        PUSH HL
        CALL BYTES
        POP HL
        POP BC
        ADD HL,BC
        PUSH HL''')
def expected(live,pages,res,payload):
    overhead=8192+pages*128
    total=8388608
    free=total-overhead-pin-res-payload
    fields=[total,free]+([overhead,pin] if split else [overhead+pin])+[res,payload]
    assert sum(fields[1:])==total
    return struct.pack('<HHHBB'+'I'*len(fields),256,0,live,backend,128,*fields)
def db(x):return '        DB '+','.join(map(str,x))+'\n'
p=P('start.mac')
s=p.read_text()
p.write_text(s[:s.index('EXPECT:')].replace('LD B,27',f'LD B,{n-2}')+'EXPECT:\n'+db(expected(0,0,0,0))+'READY0:\n')
# Use a nonaligned application block. Test changed fields, guards and invalid lengths.
src="""        ASEG
        ORG 0100H
QBUF EQU 0A4FBH
        DI
        LD SP,0B000H
        LD A,1
        LD (0B820H),A
"""
tables=''
def check(tag,*state):
    global src,tables
    src+=f'        LD A,{65+tables.count(":")}\n        LD (FAILMSG+14),A\n        LD HL,{tag}\n        CALL VERIFY\n'
    tables+=tag+':\n'+db(bytes([n,10])+expected(*state))
check('EMPTY',0,0,0,0)
for invalid in (29,34 if n==30 else 30,0,255):
    src+=f'        LD A,{invalid}\n        CALL REJECT\n'
src+='''        LD HL,129
        LD (QBUF+2),HL
        LD HL,0
        LD (QBUF+4),HL
        LD HL,10
        CALL ISSUE
'''
check('ONE',1,2,0,256)
src+='''        LD HL,257
        LD (QBUF+2),HL
        LD HL,0
        LD (QBUF+4),HL
        LD HL,2058
        CALL ISSUE
        LD HL,(QBUF+6)
        LD (HELD),HL
        LD HL,(QBUF+8)
        LD (HELD+2),HL
'''
check('BOTH',2,2,384,256)
src+='''        LD BC,16
        CALL GROW
'''
check('FULLPG',18,2,384,2304)
src+='''        LD BC,1
        CALL GROW
'''
check('SPILL',19,4,384,2432)
src+='''        LD HL,(HELD)
        LD (QBUF+2),HL
        LD HL,(HELD+2)
        LD (QBUF+4),HL
        LD HL,262
        CALL ISSUE
'''
check('UNHELD',18,4,0,2432)
src+='''        LD BC,239
        CALL GROW
'''
check('HIGHCT',257,30,0,33024)
src+='''        LD HL,2818
        CALL ISSUE
'''
check('CLEAN',0,0,0,0)
src+=f'''        LD DE,PASSMSG
        JR EXIT
FAIL:   LD DE,FAILMSG
EXIT:   LD C,9
        CALL 5
        JP 0
GROW:   PUSH BC
        LD HL,1
        LD (QBUF+2),HL
        DEC HL
        LD (QBUF+4),HL
        LD HL,10
        CALL ISSUE
        POP BC
        DEC BC
        LD A,B
        OR C
        JR NZ,GROW
        RET
ISSUE:  LD (QBUF),HL
        LD DE,QBUF
        LD C,190
        CALL 5
        OR A
        JP NZ,FAIL
        RET
POISON: LD HL,QBUF-1
        LD DE,QBUF
        LD BC,256
        LD (HL),165
        LDIR
        RET
VERIFY: PUSH HL
        CALL POISON
        LD HL,{2560+n}
        CALL ISSUE
        POP DE
        LD HL,QBUF
        LD B,{n}
MATCH:  LD A,(DE)
        CP (HL)
        JP NZ,FAIL
        INC HL
        INC DE
        DJNZ MATCH
        LD A,(QBUF-1)
        CP 165
        JP NZ,FAIL
        LD B,{256-n}
        JR TAIL
REJECT: PUSH AF
        CALL POISON
        POP AF
        LD L,A
        LD H,10
        LD (QBUF),HL
        PUSH HL
        LD C,190
        LD DE,QBUF
        CALL 5
        OR A
        JP Z,FAIL
        POP DE
        LD HL,(QBUF)
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD HL,QBUF+2
        LD B,254
TAIL:   LD A,(HL)
        CP 165
        JP NZ,FAIL
        INC HL
        DJNZ TAIL
        RET
HELD:   DW 0,0
PASSMSG: DB 'INFO TEST PASS$'
FAILMSG: DB 'INFO TEST FAIL?$'
'''+tables+'        END\n'
P('acct.mac').write_text(src)
with TemporaryDirectory() as tmp:
    P('acct.bin').write_bytes(assemble(P(tmp),'z80asm','acct',src,256)[0])
edit('run.py'," put(b'AUDIT   COM',audit)"," put(b'AUDIT   COM',audit)\n put(b'ACCT    COM',Path('acct.bin').read_bytes())")
edit('run.py',"  print('PASS ABI'", """  run('acct','INFO TEST (PASS|FAIL)')
  assert b'INFO TEST PASS' in t.data and b'INFO TEST FAIL' not in t.data
  print('PASS ABI'""")
edit('mixsrc.mac','CALL INFO\n        JP C,BAD\n        LD HL,(AVAIL)','CALL INFO\n        JP C,BAD\n        LD HL,(AVAIL+4)')
