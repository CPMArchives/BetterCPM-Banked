"""Only edit generated study copies. Preserve Phase B with ORIGINAL=1."""
from pathlib import Path as P
p=P('dispatch.mac')
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
# The serialized banked code cannot reenter. Preserve the two temporary
# words in operands rather than on the interruptible service stack.
edit('GETEXT: LD A,H\n        PUSH HL\n        CALL ELOAD\n        POP HL','''GETEXT: LD A,H
        LD (EXTSAVE+1),HL
        CALL ELOAD
EXTSAVE:LD HL,0''')
i=s.index('        PUSH BC\n        CALL RUNS',s.index('SURVEY:'))
j=s.index('INFO:',i)
s=s[:i]+'''        LD (ROWSAVE+1),BC
        CALL RUNS
        RET C
        CALL ROWADD
ROWSAVE:LD BC,0
        JP ALLKEEP
'''+s[j:]
if P.cwd().name=='cp':
 # The vector is at FDFFh on this target. Keep all 48 saved bytes available.
 edit('        LD SP,0FD78H','        LD SP,0FD80H')
else:
 # During switcher entry the top page is the system page. Do not dereference DE.
 # Enable reception for 190 and decide on continued reception after decoding.
 i=s.index('GO:     LD A,(ARMED)')
 j=s.index('RELEASEX:',i)
 s=s[:i]+'''GO:     LD A,(DETAIL)
        OR A
        JP NZ,LEND
        LD A,C
        AND 0FEH
        CP 4
        JP Z,LEND
        CALL CLOSEIRQ
        JP LEND
'''+s[j:]
 q=P('run.py')
 r=q.read_text()
 key="bytes.fromhex('d979febe20387ad690fe6c3031131a1bfe0a2806e6fefe042024')"
 assert r.count(key)==1
 q.write_text(r.replace(key,"bytes.fromhex('d979febe20381812')+bytes(18)"))
p.write_text(s)
if P.cwd().name=='rc':
 # Keep the BIOS stack until FD5D masks the bridge and picks up FBFD.
 edit('        OUT (121),A\n        LD SP,0FD53H\n        JP 0FD5DH\nDECLBACK:', '        OUT (121),A\n        JP 0FD5DH\nDECLBACK:')
 edit('RESIZEX: CALL NEWSIZE\n        RET C','''RESIZEX: LD DE,SIZE
        CALL GETSIZE
        SCF
        RET NZ
        OR A''')
 p.write_text(s)
# RESIZE was testing the address of SIZE+2 instead of the low-word difference.
edit('''        SBC HL,DE
        LD HL,SIZE+2
        SBC A,(HL)
        JR C,KEEPOLD
        OR H
        OR L''','''        SBC HL,DE
        LD B,H
        LD C,L
        LD HL,SIZE+2
        SBC A,(HL)
        JR C,KEEPOLD
        OR B
        OR C''')
p.write_text(s)
