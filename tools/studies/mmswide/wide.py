from pathlib import Path as P
root=P(__file__).resolve().parent
def change(name,*pairs):
 p=P(name)
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s)
change('core.mac',('XOR 16','XOR 13'),('LD H,16','LD H,13'))
change('size.py',('START=0x1000','START=0xd00'))
if P('cp.mac').exists():change('cp.mac',('0FC6H','0CC6H'))
change('gen.py',('0x800','0x400'),('-2048','-1024'),('2048+len(data)<=4096','1024+len(data)<=3328'),('0800H','0400H'))
if '0x7c6' in P('gen.py').read_text():
 change('gen.py',('0x7c6','0x8c6'),('0xfc6','0xcc6'))
p=P('dispatch.mac')
s=p.read_text()
s=s[:s.index('WIDTH:')]+(root/'index.mac').read_text()+s[s.index('READY:'):]
s=s.replace('LD BC,4\n        LDIR\n        POP AF','LD BC,4\n        LDIR\n        LD A,(VACHI)\n        LD (0AA1EH),A\n        POP AF')
s=s[:s.index('STAMP:')]+'''STAMP:  LD HL,HISTORY
UP:     INC (HL)
        INC HL
        JR Z,UP
        LD HL,HISTORY
        LD DE,0AA38H
        LD BC,4
        LDIR
        LD HL,(LASTID)
        LD DE,64
        ADD HL,DE
        LD DE,320
        LD A,(HISTORY)
        LD (HL),A
        ADD HL,DE
        LD A,(HISTORY+1)
        LD (HL),A
        ADD HL,DE
        LD A,(HISTORY+2)
        LD (HL),A
        LD A,(HISTORY+3)
        LD (IX+1),A
        OR A
        RET
'''+s[s.index('HISTORY:'):]
p.write_text(s)
p=P('services.mac')
s=p.read_text().replace('LD HL,01000H','LD HL,00D00H')
i=s.index('        LD A,(HL)\n        INC HL\n        PUSH HL\n        CALL PTR')
s=s[:i]+'''        LD A,(HL)
        DEC HL
        LD B,(HL)
        DEC HL
        LD C,(HL)
        INC HL
        INC HL
        INC HL
        PUSH HL
        LD L,A
        LD H,0
        CALL PTR
; For a stale low slot or different first physical unit, select slot +256.
        LD A,(HL)
        OR A
        JR Z,UPPER
        INC HL
        INC HL
        LD A,(HL)
        INC HL
        CP C
        JR NZ,REWIND
        LD A,(HL)
        CP B
REWIND: DEC HL
        DEC HL
        DEC HL
        JR Z,RESOLVED
UPPER:  LD DE,-1792
        ADD HL,DE
RESOLVED:
'''+s[s.index('        LD A,(HL)\n        AND 127',i):]
s=s.replace('LD A,(WIDTH)\n        LD B,A\n        LD A,(OWNER)\n        LD C,A','LD BC,(WIDTH)').replace('        CP C\n        JR NZ,KEEP','        PUSH HL\n        LD HL,OWNER\n        CP (HL)\n        POP HL\n        JR NZ,KEEP').replace('        DJNZ CLEARALL','        DEC BC\n        LD A,B\n        OR C\n        JR NZ,CLEARALL')
i=s.index('        LD A,(WIDTH)',s.index('INFO:'))
s=s[:i]+'''        LD BC,(WIDTH)
        LD IX,0
SLOTS:  LD A,(HL)
        OR A
        JR NZ,USED
        INC IX
USED:   ADD HL,DE
        DEC BC
        LD A,B
        OR C
        JR NZ,SLOTS
        PUSH IX
        POP HL
        LD A,L
        LD (VACANT),A
        LD A,H
        LD (VACHI),A
        OR A
        RET
'''+s[s.index('; IY points'):]
s=s[:s.index('PTR:    LD E,A')]+'''BOUND:  JP CHECKBOUND
LOCATE: OR A
        LD HL,(PRIMARYID)
        JR Z,SELECTED
        LD HL,(SECONDID)
SELECTED:
        LD (LASTID),HL
        CALL PTR
        PUSH HL
        POP IX
        OR A
        RET
'''+s[s.index('DATA0:'):]
p.write_text(s)
# Leave the original matched 255-object trial available as a control.
import sys
if 'wide' not in sys.argv: sys.exit()
p=P('bench.mac')
s=p.read_text()
s=s[:s.index('        LD A,1\n        JR Z,SMALL')]+'''        LD HL,1
        JR Z,SMALL
        LD HL,317
SMALL:  LD (0AC10H),HL
MORE:   CALL ALLOC
        JP C,BAD
        LD HL,(0AC10H)
        DEC HL
        LD (0AC10H),HL
        LD A,H
        OR L
        JR NZ,MORE
        LD HL,(43576)
        LD (43568),HL
        LD HL,(43578)
        LD (43570),HL
        CALL FILL
        JP C,BAD
'''+s[s.index('        LD A,2\n        LD (OWNER)'):]
p.write_text(s)
p=P('edge.mac')
s=p.read_text()
for n in (258,261,263,265):
 s=s.replace(','+str(n)+'\n',','+str(n+65)+'\n')
exec(P('../guest.py').read_text().split('start(1);stage')[0])
stage('D');start(1);mark(250)
# Prior serials: 323 on second exit, through 333 in regression,
# 255 timed plus one full allocation. Every new handle must be unique.
word('0AC10H',590)
label('BATCH');chk('ALLOC');current()
a('LD HL,(0AC10H)','LD DE,(0AA30H)','OR A','SBC HL,DE','JP NZ,BAD',
  'LD HL,(0AA32H)','LD A,H','OR L','JP NZ,BAD',
  'LD HL,(0AC10H)','INC HL','LD (0AC10H),HL','LD DE,910','OR A','SBC HL,DE','JR NZ,BATCH')
mark(251);chk('ALLOC',True);chk('RESERVE',True)
chk('INFO');a('LD HL,(AVAIL)','LD DE,65216','OR A','SBC HL,DE','JP NZ,BAD','LD A,(AVAIL+2)','OR A','JP NZ,BAD')
ref(590);label('ALLLIVE');chk('QUERY')
a('LD HL,(0AA30H)','INC HL','LD (0AA30H),HL','LD DE,910','OR A','SBC HL,DE','JR NZ,ALLLIVE')
mark(252);stage('E')
def byte(k):
 chk('READ');a('LD A,(0B000H)','CP '+str(k),'JP NZ,BAD')
for i,j in [(590,23),(846,89),(845,110),(909,177)]:
 ref(i);put('VALUE',j);chk('FILL')
for i,j in [(590,23),(846,89),(845,110),(909,177)]:
 ref(i);byte(j)
ref(590);word('TOFF',0);put('TOFF+2',0);word('0AA34H',846);word('0AA36H',0);chk('COPY')
ref(846);byte(23);put('0B000H',57);chk('WRITE');byte(57)
word('SIZE',256);chk('RESIZE');byte(57)
word('SIZE',0);put('SIZE+2',128);chk('RESIZE',True);byte(57)
ref(590);byte(23);ref(909);chk('FREE');chk('QUERY',True)
start(1);chk('RESERVE');chk('QUERY',True);current();chk('QUERY');chk('READ',True)
ref(846);put('NEWHO',2);chk('TRANSFER');chk('QUERY',True);current();chk('QUERY',True)
put('OWNER',2);byte(57);put('OWNER',1);chk('FREEALL')
put('OWNER',2);byte(57);chk('FREEALL');chk('QUERY',True)
word('SIZE',0);put('SIZE+2',128);chk('ALLOC');current();chk('QUERY');chk('FREEALL');mark(253)
p.write_text(s.replace('DONEH:', '\n'.join(out)+'\nDONEH:'))
