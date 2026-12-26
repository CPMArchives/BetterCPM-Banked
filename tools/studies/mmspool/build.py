from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
def change(file,*pairs):
 p=P(file)
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s)
change('size.py',('START=0x1000','START=0x1500'))
change('core.mac',('XOR 16','XOR 21'),('LD H,16','LD H,21'))
change('services.mac',('LD HL,01000H','LD HL,01500H'))
change('dispatch.mac',('        CALL CHECKGEN','''        LD A,(OWNER)
        CP 127
        JP NC,INVALID
        LD A,C
        CP 14
        JR C,PARENT
        CALL GROUP
        JP RESTORE
PARENT: CALL CHECKGEN'''),('TEMPLATE:',(root/'groups.mac').read_text()+'TEMPLATE:'),
('        LD A,(NEWHO)\n        CALL VALIDID','        LD A,(NEWHO)\n        CP 127\n        JP NC,ERROR\n        CALL VALIDID'))
if sys.argv[1]=='cp':
 change('cp.mac',('0FC6H','013C6H'))
 change('gen.py',('0x7c6','0xbc6'),('0xfc6','0x13c6'))
change('gen.py',('2048+len(data)<=4096','2048+len(data)<=5120'),("INFO FREEALL'.split()","INFO FREEALL MAP UNMAP PALLOC PFREE PREAD PWRITE PQUERY PTRANSFER PALL'.split()"))
p=P('run.py')
s=p.read_text()
s=s[:s.index("   run('config /set")]+"""   run('q5check','MMS PASS')
   run('big','PASS 64512')
   run('mmspages','MMS PASS')
"""+s[s.index('   if n==0:'):]
p.write_text(s)
exec(P('../guest.py').read_text().split('start(1);stage')[0])
start(1);stage('A');mark(230)
def info(n):
 chk('INFO')
 a('LD HL,(AVAIL)',f'LD DE,{n%65536}','OR A','SBC HL,DE','JP NZ,BAD','LD A,(AVAIL+2)',f'CP {n>>16}','JP NZ,BAD')
info(65536);save('start')
start(1);stage('B');put('VALUE',0);mark(231)
# New group consumes serial 1, children 2..17, next root 18 etc.
word('0AC10H',0);word('0AC12H',0)
def expect():
 a('LD HL,(0AC10H)','LD A,L','AND 15','LD HL,(0AC12H)','JR NZ,SKIPID','INC HL')
 label('SKIPID');a('INC HL','LD (0AC12H),HL')
def loop(name):
 a('LD HL,(0AC10H)','INC HL','LD (0AC10H),HL','LD A,H','CP 8','JP NZ,'+name)
label('BUILD');chk('PALLOC');current();expect()
a('LD DE,(0AA30H)','OR A','SBC HL,DE','JP NZ,BAD','LD HL,(0AA32H)','LD A,H','OR L','JP NZ,BAD')
a('LD HL,(0AC10H)','LD (0B000H),HL','LD A,L','XOR H','LD (0B07FH),A')
chk('PWRITE');loop('BUILD');mark(232);info(65536-2176);save('bench')
start(1);stage('C');put('VALUE',0);word('0AC10H',0);word('0AC12H',0)
mark(233);label('VERIFYG');expect();a('LD (0AA30H),HL');word('0AA32H',0)
chk('PQUERY');a('LD A,(0AA1CH)','CP 1','JP NZ,BAD')
chk('PREAD');a('LD HL,(0AC10H)','LD A,L','XOR H','LD DE,0B07FH','LD B,A','LD A,(DE)','CP B','JP NZ,BAD','LD DE,(0B000H)','OR A','SBC HL,DE','JP NZ,BAD')
loop('VERIFYG');mark(234);stage('D');info(65536-2176)
# Group in second size class. Reject third record.
word('SIZE',256);chk('PALLOC');current();info(65536-2176-33)
for n in [0,1]:
 put('VALUE',n);put('0B000H',51+n);chk('PWRITE')
put('VALUE',2);chk('PWRITE',True);chk('PREAD',True)
for n in [0,1]:
 put('VALUE',n);chk('PREAD');a('LD A,(0B000H)',f'CP {51+n}','JP NZ,BAD')
chk('PFREE');chk('PQUERY',True);info(65536-2176)
# Reuse an interior hole and preserve a transferred object during the sweep.
stage('E');start(1);ref(2);chk('PFREE');chk('PQUERY',True);chk('PALLOC');chk('PQUERY',True);current();chk('PQUERY');info(65536-2176)
ref(2176);put('NEWHO',2);chk('PTRANSFER');chk('PQUERY',True);current();chk('PQUERY',True);put('OWNER',2);chk('PQUERY')
put('OWNER',1);mark(235);chk('PALL');mark(236);info(65536-17)
put('OWNER',2);put('VALUE',0);chk('PREAD');a('LD HL,(0B000H)','LD DE,2047','OR A','SBC HL,DE','JP NZ,BAD')
chk('PALL');chk('PQUERY',True);info(65536);mark(237)
# 16 free records cannot fund a 17-record backing object.
stage('F');start(1);word('SIZE',0xf800);put('SIZE+2',127);chk('ALLOC');current();info(16)
start(1);chk('PALLOC',True);info(16);chk('QUERY');chk('FREE');info(65536)
# Exact fit and refusal at the next group boundary.
word('SIZE',0xf780);put('SIZE+2',127);chk('ALLOC');current();start(1)
put('0AC10H',16);label('EXACT');chk('PALLOC');a('LD HL,0AC10H','DEC (HL)','JR NZ,EXACT')
info(0);chk('PALLOC',True);info(0);chk('QUERY');chk('PALL');info(17);chk('FREE');info(65536)
word('SIZE',0);put('SIZE+2',128);chk('ALLOC');current();chk('QUERY');chk('FREE');info(65536);mark(238)
save('edge')
if sys.argv[2]=='bulk':
 if sys.argv[1]=='cp':
  change('gen.py',('0xbc6','0xac6'),('0x13c6','0x12c6'))
  change('cp.mac',('013C6H','012C6H'))
 else:change('gen.py',('<=5120','<=4864'))
 change('services.mac',('; Replace the COUNT','BULKSWEEP:\n; Replace the COUNT'))
 change('dispatch.mac',('GINIT:  CALL GCOUNT','''GINIT:  CALL GCOUNT
        DEC H
        LD A,(GWHO)
        LD (HL),A
        INC H'''),('GISSUE: LD HL,HISTORY','''GISSUE: CALL GCOUNT
        DEC H
        LD A,(GWHO)
        CP (HL)
        JR Z,GSAME
        LD (HL),0
GSAME:  LD HL,HISTORY'''),('        JR C,GASKIP\n        CALL GLOAD','''        JR C,GASKIP
        CALL GCOUNT
        DEC H
        LD A,(HL)
        OR A
        JR Z,GMIX
        LD A,(GWHO)
        CP (HL)
        JR Z,GADROP
        JR GASKIP
GMIX:   CALL GLOAD'''),('GADROP: CALL DROP\n        RET C','''GADROP: LD (IX+0),080H'''),('        JR NZ,GANEXT\n        OR A\n        RET','''        JR NZ,GANEXT
        XOR A
        LD (OWNER),A
        JP BULKSWEEP'''))
else:assert sys.argv[2]=='plain'
# Continue with a mixed-owner capacity test in the same transient.
out.clear()
stage('G');start(1);word('0AC10H',0);mark(239)
label('MIXED')
a('LD A,(0AC10H)','AND 15','LD A,1','JR NZ,NORMALG','INC A')
label('NORMALG');a('LD (OWNER),A');chk('PALLOC')
a('LD A,(OWNER)','CP 2','JR NZ,SKIPWRITE');current()
a('LD HL,(0AC10H)','LD (0B000H),HL');chk('PWRITE')
label('SKIPWRITE')
a('LD HL,(0AC10H)','INC HL','LD (0AC10H),HL','LD DE,1024','OR A','SBC HL,DE','JR NZ,CONTINUEG')
info(65536-1088);mark(240)
label('CONTINUEG')
a('LD HL,(0AC10H)','LD DE,2880','OR A','SBC HL,DE','JP NZ,MIXED')
mark(241);info(65536-3060);chk('PALLOC',True);info(65536-3060)
put('OWNER',2);chk('PQUERY');chk('PREAD');a('LD HL,(0B000H)','LD DE,2864','OR A','SBC HL,DE','JP NZ,BAD')
put('OWNER',1);mark(242);chk('PALL');mark(243);info(65536-3060)
put('OWNER',2);chk('PREAD');a('LD HL,(0B000H)','LD DE,2864','OR A','SBC HL,DE','JP NZ,BAD')
mark(244);chk('PALL');mark(245);info(65536);chk('PQUERY',True)
word('SIZE',0);put('SIZE+2',128);chk('ALLOC');current();chk('FREE');info(65536);mark(246)
p=P('edge.mac')
p.write_text(p.read_text()+'\n'.join(out)+'\n')
