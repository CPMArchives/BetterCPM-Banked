"""Run in a second generated G24 or G build. Seed the serialized counter only."""
from pathlib import Path as P
import sys
n=3 if sys.argv[1]=='G24' else 4
p=P('dispatch.mac')
s=p.read_text()
p.write_text(s.replace('HISTORY: DB '+','.join(['0']*n),'HISTORY: DB '+','.join(['253']+['255']*(n-1))))
p=P('run.py')
s=p.read_text()
p.write_text(s[:s.index('  for n in range(2):')]+"""  run('big','PASS 64512')
"""+s[s.index("  print('PASS',tag"):])
src='''        LD A,30
        LD (OWNER),A
        INC A
        LD (NEWHO),A
        LD HL,128
        LD (SIZE),HL
        XOR A
        LD (SIZE+2),A
        LD A,230
        OUT (115),A
        CALL ALLOC
        JP C,BAD
        LD A,(0AA38H)
        CP 254
        JP NZ,BAD
        LD HL,0AA38H
        LD DE,0AA30H
        LD BC,4
        LDIR
        CALL TRANSFER
        JP C,BAD
        LD A,31
        LD (OWNER),A
        INC A
        LD (NEWHO),A
        CALL QUERY
        JP NC,BAD
        LD HL,0AA38H
        LD DE,0AA30H
        LD B,'''+str(n)+'''
MAXID:  LD A,(HL)
        CP 255
        JP NZ,BAD
        LD (DE),A
        INC HL
        INC DE
        DJNZ MAXID
        CALL QUERY
        JP C,BAD
        CALL TRANSFER
        JP NC,BAD
        CALL ALLOC
        JP NC,BAD
        CALL RESERVE
        JP NC,BAD
        CALL QUERY
        JP C,BAD
        CALL FREE
        JP C,BAD
        CALL INFO
        JP C,BAD
        LD A,(AVAIL+2)
        CP 1
        JP NZ,BAD
        CALL ALLOC
        JP NC,BAD
        LD A,231
        OUT (115),A
'''
P("start.mac").write_text(src)
