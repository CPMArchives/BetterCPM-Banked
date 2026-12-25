from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
v,variant=sys.argv[1:]
stress=variant=='stress'
if stress:variant='quick'
k={'base':0,'one':1,'multi':16,'early':16,'roll':4,'quick':16}[variant]
p=P('dispatch.mac')
s=p.read_text()
import re
s=re.sub(r'HISTORY: DW [0-9]+,65535','HISTORY: DW 0,0',s)
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
if k:
 code=(root/'runs.mac').read_text().replace('@K@',str(k)).replace('@BYTES@',str(4*k-1)).replace('@LEN@',str(4*k))
 edit('TEMPLATE:',code+'TEMPLATE:')
 edit('        LD (NEED),HL\n        EX DE,HL','''        LD (NEED),HL
        LD (SNEED),HL
        XOR A
        LD (SFLAG),A
        EX DE,HL''')
 edit('NEXTU:  CALL TAKEU','''NEXTU:  LD A,(SFLAG)
        OR A
        JR Z,SNORMAL
        LD HL,(SPTR)
        INC HL
        INC HL
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD (SPTR),HL
        LD (CURSOR),DE
SNORMAL: CALL TAKEU''')
 edit('RUNDONE: LD (CURSOR),DE','''RUNDONE: LD A,(SFLAG)
        OR A
        JR Z,SADVANCE
        LD HL,(SLOW)
        LD (CURSOR),HL
        JR SSTORE
SADVANCE: LD (CURSOR),DE
SSTORE:''')
 edit('        JR NZ,NEXTU','        JP NZ,NEXTU')
 edit('ROLL:   CALL DROP\n        SCF\n        RET','''ROLL:   CALL DROP
        LD A,(SFLAG)
        OR A
        JP NZ,ERROR
        CALL SLOTS
        JP NZ,ERROR
        CALL NEWD
        RET C
        LD A,(OWNER)
        LD (IY+0),A
        XOR A
        CALL PLAN
        JR C,SFAIL
        LD DE,(SNEED)
        LD (NEED),DE
        OR A
        SBC HL,DE
        JR C,SFAIL
        LD HL,(CURSOR)
        LD (SLOW),HL
        LD A,1
        LD (SFLAG),A
        JP NEXTU
SFAIL:  CALL DROP
        SCF
        RET''')
 edit('MXWALK:', '''MXWALK: CALL SLOTS
        JR NZ,SOLD
        LD A,(MXSKIP)
        CALL PLAN
        RET C
        JP MXOUT
SOLD:''')
p.write_text(s)
if variant in ('early','roll','quick'):
 a=s.index('        LD (SNEED),HL')
 b=s.index('        EX DE,HL',a)
 s=s[:a]+s[b:]
 a=s.index('ROLL:   CALL DROP')
 b=s.index('RECENT:',a)
 s=s[:a]+'''ROLL:   CALL DROP
        SCF
        RET
'''+s[b:]
 s=s.replace('NEXTU:  LD A,(SFLAG)','''        XOR A
        LD (SFLAG),A
        LD HL,(NEED)
        DEC HL
        LD A,H
        OR L
        JR Z,NEXTU
        CALL SLOTS
        JR NZ,NEXTU
        LD HL,(CURSOR)
        LD (SLOW),HL
        LD DE,(FREEU)
        ADD HL,DE
        LD A,H
        OR L
        JR Z,NEXTU
        XOR A
        CALL PLAN
        JP C,ROLL
        LD DE,(NEED)
        OR A
        SBC HL,DE
        JP C,ROLL
        LD A,1
        LD (SFLAG),A
NEXTU:  LD A,(SFLAG)''').replace('SNEED: DW 0\n','')
 p.write_text(s)
if variant in ('roll','quick'):
 exec((root/'rolling.py').read_text())
 if variant=='quick':exec((root/'quick.py').read_text())
 p.write_text(s)
# Reuse the parent guest generator, changing only fixture construction.
src=(root.parent/'mmsmax/build.py').read_text()
src=src[src.index('# Each fixture'):src.index("if variant=='tail':")]
src=src.replace('base=serial\nalloc(4590)',"""base=serial
add('LD A,248\\nOUT (115),A')
alloc(4590)
add('LD A,249\\nOUT (115),A')""")
a=src.index('drop(base+3001)')
b=src.index('clear(1)',a)
src=src[:a]+"""for count in range(1,18):
 drop(base+3001+2*(count-1))
 if count in (1,2,4,16,17):
  probe(str(count)+' separated holes',60372+count,60372+count-1 if count<=k or rolling else count)
drop(base+3002)
probe('18 slots including adjacent holes',60390,60390)
"""+src[b:]
src=src.replace('for old in [base+3001,base+3002]:','for old in [base+3001+2*j for j in range(17)]+[base+3002]:')
src=src.replace(" size(units*128+1)",""" if i==234:
  add('LD A,250\\nOUT (115),A')
  size(129)
  add('CALL ALLOC')
  if k:
   add('JP C,BAD')
   serial+=1
  else:add('JP NC,BAD')
  add('LD A,251\\nOUT (115),A')
  if k:clear(3)
  add('CALL SAMEINFO')
 size(units*128+1)""")
src=src.replace(" add('CALL ALLOC\\nJP NC,BAD\\nCALL SAMEINFO')",""" if i==234:add('LD A,252\\nOUT (115),A')
 add('CALL ALLOC\\nJP NC,BAD')
 if i==234:add('LD A,253\\nOUT (115),A')
 add('CALL SAMEINFO')""")
src=src.replace("  clear(3)\n", """  if i in (234,236,238,240,242,244):
   add('CALL DATA')
  clear(3)
""")
src=src.replace('DONE:',(root/'data.mac').read_text()+'DONE:')
if stress:exec((root/'stress.py').read_text())
exec(src,{'P':P,'k':k,'rolling':variant in ('roll','quick')})
