from pathlib import Path as P
import os
mode=os.environ['ROUTE']
assert mode in ('tail','post','double','slots','observe')
p=P('gen.py')
s=p.read_text()
a=s.index('PROXY:  PUSH BC')
b=s.index('PROXYEND:',a)
proxy=s[a:b]
if mode!='tail':
 path='''        PUSH AF
        LD A,203
        OUT (115),A
        POP AF
        CALL 0FD00H
        PUSH AF
        LD A,255
        OUT (115),A
        POP AF
        RET
'''
 if mode=='double':
  path=path.replace('CALL 0FD00H','CALL 0B700H+INNER-PROXY')+'INNER:  NOP\n'+path
 if mode=='observe':
  # This mix keeps the request high. Undo an unexpected MAP before RET to low code.
  path=path.replace('        RET\n','''        OR A
        RET NZ
        LD A,(0ADFAH)
        CP 13
        JR NZ,ORDINARY
        POP HL
        PUSH HL
        LD A,H
        CP 090H
        JR NC,ORDINARY
        LD BC,00EBEH
        LD DE,0
        CALL 0FD00H
        OR A
        JP NZ,0
        LD A,237
        OUT (115),A
        LD A,1
        RET
ORDINARY: XOR A
        RET
''')
 else:
  path='''        INC DE
        LD A,(DE)
        DEC DE
        CP 13
        JP Z,0FD00H
'''+path
 proxy=proxy.replace('        JP 0FD00H\n',path)
 s=s[:a]+proxy+s[b:]
p.write_text(s)
p=P('run.py')
s=p.read_text()
if mode=='slots':
 a=s.index("  run('mmsmix')",s.index("  run('rsx unload tick'"))
 s=s[:a]+"""  for ordinal in range(2,8):
   run('rsx load counter','RSX updated')
   run('count','01 counter')
   run('chain','MMS PASS')
   run('count','31 counter')
   run('rsx unload tick','RSX updated')
   run('count','Service unavailable')
"""+s[a:].replace("count(b'MMS PASS')==5","count(b'MMS PASS')==11")
p.write_text(s)
if mode=='slots' and os.getenv('NDRCHECK'):
 p=P('gen.py')
 s=p.read_text().replace('        LD (TICK+1),HL','''        LD (TICK+1),HL
        LD C,182
        LD DE,NDRREQ
        CALL 5
        OR A
        JP NZ,BAD
        LD (NDRPTR+1),HL
        EX DE,HL
        LD HL,(TICK+1)
        OR A
        SBC HL,DE
        LD DE,@STRIDE@
        LD B,7
SLOT:   LD A,225
        OUT (115),A
        OR A
        SBC HL,DE
        JR Z,RESOLVED
        DJNZ SLOT
        JP BAD
RESOLVED:
        LD A,2
        LD HL,09000H
        LD C,190
NDRPTR: CALL 0
        OR A
        JP NZ,BAD
        LD A,226
        OUT (115),A''').replace('PROXY:  PUSH BC',"""NDRREQ: DB 1,20,0,0,'NDR ',2,0
        DS 10,0
PROXY:  PUSH BC""")
 s=s.replace("@STRIDE@", "4" if P.cwd().name=="cp" else "7")
 p.write_text(s)
