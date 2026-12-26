from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
v,variant=sys.argv[1:]
assert variant in ('scan','suffix','tail')
s=P('dispatch.mac').read_text()
pred=(root/'predict.mac').read_text()
if variant!='scan':
 pred=pred.replace('; @suffix@','''; From the low-water cursor to the end every unit is free
        ; if the remaining address count equals FREEU.
        LD HL,(CURSOR)
        LD DE,(FREEU)
        ADD HL,DE
        LD A,H
        OR L
        JR NZ,MXWALK
        CALL MXSLOT
        JP C,MXZERO
        JP MXALL
MXWALK:''')
s=s.replace('CP 13\n        JR NC,INVALID','CP 14\n        JR NC,INVALID').replace('INFO,FREEALL,BOOT','INFO,FREEALL,BOOT,PREDICT').replace('TEMPLATE:',pred+'TEMPLATE:')
P('dispatch.mac').write_text(s)
p=P('gen.py')
p.write_text(p.read_text().replace("FREEALL BOOT'.split","FREEALL BOOT PREDICT'.split"))
# Each fixture sets up the real pool through public-style private calls.
tests=[]
def setup():
 global t,serial
 t='        LD A,1\n        LD (OWNER),A\n'
 serial=0
def add(s):
 global t
 t+=''.join((line if ':' in line else '        '+line)+'\n' for line in s.splitlines())
def owner(o): add(f'LD A,{o}\nLD (OWNER),A')
def size(n):add(f'LD HL,{n%65536}\nLD (SIZE),HL\nLD A,{n//65536}\nLD (SIZE+2),A')
def alloc(n,who=1,units=1,pairs=False):
 global serial
 size(128*units)
 label='L'+str(len(t))
 add(f'LD HL,{n}\nLD (0AC00H),HL\n{label}:')
 for o in ([1,2] if pairs else [who]):
  owner(o)
  add('CALL ALLOC\nJP C,BAD')
  serial+=n
 add(f'LD HL,(0AC00H)\nDEC HL\nLD (0AC00H),HL\nLD A,H\nOR L\nJR NZ,{label}')
def clear(*owners):
 for o in owners:
  owner(o)
  add('CALL FREEALL\nJP C,BAD')
def drop(id):
 owner(1)
 add(f'LD HL,{id}\nLD (0AA30H),HL\nLD HL,0\nLD (0AA32H),HL\nCALL FREE\nJP C,BAD')
def probe(name,free,units):
 global serial
 i=210+len(tests)*2
 tests.append((i,name,free,units))
 owner(3)
 add(f'''LD A,{i}
LD (FAILED+8),A
CALL INFO
JP C,BAD
LD HL,(AVAIL)
LD DE,{free}
OR A
SBC HL,DE
JP NZ,BAD
LD HL,AVAIL
LD DE,0AC10H
LD BC,12
LDIR
LD A,{i}
OUT (115),A
CALL PREDICT
JP C,BAD
LD A,{i+1}
OUT (115),A
LD HL,(AVAIL)
LD DE,{units*128%65536}
OR A
SBC HL,DE
JP NZ,BAD
LD A,(AVAIL+2)
CP {units//512}
JP NZ,BAD
CALL SAMEINFO''')
 size(units*128+1)
 add('CALL ALLOC\nJP NC,BAD\nCALL SAMEINFO')
 if units:
  size(units*128)
  serial+=1
  add(f'''CALL ALLOC
JP C,BAD
LD HL,(0AA38H)
LD DE,{serial}
OR A
SBC HL,DE
JP NZ,BAD
LD HL,(0AA3AH)
LD A,H
OR L
JP NZ,BAD''')
  clear(3)
  add('CALL SAMEINFO')
def finish(file):
 add('''JP DONE
SAMEINFO: CALL INFO
JP C,BAD
LD HL,AVAIL
LD DE,0AC10H
LD B,12
CHECK: LD A,(DE)
CP (HL)
JP NZ,BAD
INC HL
INC DE
DJNZ CHECK
RET
DONE:''')
 P(file+'.mac').write_text(t)
setup()
probe('empty',65472,65470)
alloc(1,units=65469)
probe('last unit',1,1)
alloc(1)
probe('full',0,0)
clear(1)
alloc(17)
probe('spare slots',65453,65453)
alloc(1)
probe('both tables grow',65452,65450)
alloc(1,2)
clear(1)
probe('vacant first pages',65469,65467)
clear(2)
alloc(17)
alloc(1,units=65451)
probe('two units but both tables full on page one',2,0)
clear(1)
# Three free units and two virgin pages leave just one payload unit.
clear(1)
alloc(17)
alloc(1,units=65450)
probe('three units, both pages grow',3,1)
clear(1)
# Free one interior unit before a long occupied span reaching page 40.
alloc(1)
alloc(1,2,units=40957)
clear(1)
probe('early hole with distant tail',24513,24513)
clear(2)
finish('bench')
before=serial
setup()
serial=before
alloc(36,pairs=True)
clear(1)
probe('36 holes and tail',65428,65427)
clear(2)
alloc(180,pairs=True)
clear(1)
probe('180 holes and tail',65252,65251)
clear(2)
base=serial
alloc(4590)
probe('directory limit',60372,0)
drop(base+3001)
probe('one extent slot, first hole one unit',60373,1)
drop(base+3002)
probe('two extent slots, two adjacent units and tail',60374,60374)
clear(1)
probe('G32 exhausted',65472,0)
finish('edge')
# Shift the initial serial to leave exactly the required successful issuances.
start=0xffffffff-serial
p=P('dispatch.mac')
p.write_text(p.read_text().replace('HISTORY: DW 0,0',f'HISTORY: DW {start%65536},{start//65536}'))
for file in ('bench','edge'):
 p=P(file+'.mac')
 t=p.read_text()
 import re
 t=re.sub(r'LD HL,\(0AA38H\)\n        LD DE,(\d+)',lambda m:f'LD HL,(0AA38H)\n        LD DE,{(start+int(m[1]))%65536}',t)
 t=t.replace('LD HL,(0AA3AH)\n        LD A,H','LD HL,(0AA3AH)\n        INC HL\n        LD A,H')
 for old in [base+3001,base+3002]:
  t=t.replace(f'LD HL,{old}\n        LD (0AA30H),HL\n        LD HL,0',f'LD HL,{(start+old)%65536}\n        LD (0AA30H),HL\n        LD HL,65535')
 p.write_text(t)
P('cases.txt').write_text(''.join(f'{i} {free} {units} {name}\n' for i,name,free,units in tests))
if variant=='tail':
 p=P('dispatch.mac')
 s=p.read_text()
 assert s.count('        JR NZ,MXPAGE\n')==1
 p.write_text(s.replace('        JR NZ,MXPAGE\n',(root/'tail.mac').read_text()))
