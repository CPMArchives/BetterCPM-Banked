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
change('size.py',('START=0x1000','START=0x1e00'))
change('core.mac',('XOR 16','XOR 30'),('LD H,16','LD H,30'))
p=P('services.mac')
p.write_text('DATA0:'+p.read_text().split('DATA0:')[1].split('SAVED EQU')[0])
p=P('dispatch.mac')
s=p.read_text()
p.write_text('DISPATCH:\n'+s.split('DISPATCH:\n')[1].split('        CALL CHECKGEN')[0]+'''        LD A,(OWNER)
        DEC A
        CP 127
        JR NC,INVALID
        LD A,C
        CP 13
        JR NC,INVALID
        ADD A,A
        LD E,A
        LD D,0
        LD HL,JUMPS
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        EX DE,HL
        CALL INVOKE
        JR RESTORE
INVALID: SCF
RESTORE: PUSH AF
'''+s.split('RESTORE: PUSH AF\n')[1].split('JUMPS:')[0]+'''JUMPS: DW ALLOC,FREE,READ,WRITE,ERROR,ERROR,QUERY,ERROR,ERROR,TRANSFER,INFO,FREEALL,BOOT
ACTIVE: DB 0
LOCKED EQU INVALID
'''+(root/'tables.mac').read_text())
if sys.argv[1]=='cp':
 change('cp.mac',('0FC6H','013C6H'))
 change('gen.py',('0x7c6','0xbc6'),('0xfc6','0x13c6'))
change('gen.py',('2048+len(data)<=4096','2048+len(data)<=5120'),("INFO FREEALL'.split()","INFO FREEALL BOOT'.split()"))
p=P('run.py')
s=p.read_text()
p.write_text(s[:s.index("   run('config /set")]+"""   run('q5check','MMS PASS')
   run('big','PASS 64512')
   run('mmspages','MMS PASS')
"""+s[s.index('   if n==0:'):])
exec(P('../guest.py').read_text().split('start(1);stage')[0])
def info(f,d,e,l,x):
 chk('INFO')
 for k,n in [(0,f),(2,d+256*e),(4,l),(6,x)]:
  a(f'LD HL,(AVAIL+{k})',f'LD DE,{n}','OR A','SBC HL,DE','JP NZ,BAD')
start(1);stage('A');chk('BOOT');info(65472,0,0,0,0);save('start')
def size(n):
 word('SIZE',n&65535);put('SIZE+2',n>>16)
def offset(n):
 word('OFFSET',n&65535);put('OFFSET+2',n>>16)
def empty():info(65472,0,0,0,0)
def pick():
 a('LD HL,(0AC10H)','LD A,L','AND 15','LD A,1','JR NZ,NONZERO','INC A')
 label('NONZERO');a('LD (OWNER),A','LD A,L','AND 7','ADD A,A','LD E,A','LD D,0','LD HL,SIZES','ADD HL,DE','LD E,(HL)','INC HL','LD D,(HL)','LD (SIZE),DE','DEC DE','LD (OFFSET),DE','LD HL,(0AC10H)','INC HL','LD (0AA30H),HL')
def pattern():
 a('LD HL,(0AC10H)','LD A,L','XOR H','XOR 90')
def iterate(k,n):
 a('LD HL,(0AC10H)','INC HL','LD (0AC10H),HL',f'LD DE,{n}','OR A','SBC HL,DE','JP NZ,'+k)
def constants():
 a('JP SKIPS');label('SIZES');a('DW 1,129,383,512,513,767,896,999');label('SKIPS')
start(1);stage('B');word('0AC10H',0);word('0AA32H',0);mark(230)
label('CREATE');pick();chk('ALLOC')
a('LD HL,(0AA38H)','LD DE,(0AA30H)','OR A','SBC HL,DE','JP NZ,BAD','LD HL,(0AA3AH)','LD A,H','OR L','JP NZ,BAD')
pattern();a('LD (0B000H),A');chk('WRITE')
a('LD HL,(0AC10H)','LD DE,1023','OR A','SBC HL,DE','JP NZ,PAST')
info(65472-4608-86-64,86,64,1024,1024);mark(231)
label('PAST');iterate('CREATE',2880);mark(232)
info(65472-12960-240-180,240,180,2880,2880);constants();save('bench')
stage('C');start(1);word('0AC10H',0);word('0AA32H',0);mark(233)
label('VERIFYALL');pick();chk('QUERY')
a('LD HL,(0AA1BH)','LD DE,(SIZE)','OR A','SBC HL,DE','JP NZ,BAD','LD A,(0AA1DH)','OR A','JP NZ,BAD')
chk('READ');pattern();a('LD HL,0B000H','CP (HL)','JP NZ,BAD')
iterate('VERIFYALL',2880);mark(234);constants()
stage('D');start(3);word('0AC12H',180)
label('TOP');chk('ALLOC');a('LD HL,(0AC12H)','DEC HL','LD (0AC12H),HL','LD A,H','OR L','JR NZ,TOP')
info(65472-12960-180-255-192,255,192,3060,3060);chk('ALLOC',True);current();ref(3060);chk('QUERY');chk('FREEALL');chk('QUERY',True)
info(65472-12960-240-180,240,180,2880,2880)
put('OWNER',1);mark(235);chk('FREEALL');mark(236)
info(65472-180-180-180,180,180,180,180)
put('OWNER',2);word('0AC10H',0)
label('SURV');a('LD HL,(0AC10H)','INC HL','LD (0AA30H),HL');chk('READ');pattern()
a('LD HL,0B000H','CP (HL)','JP NZ,BAD','LD HL,(0AC10H)','LD DE,16','ADD HL,DE','LD (0AC10H),HL','LD DE,2880','OR A','SBC HL,DE','JP NZ,SURV')
chk('FREEALL');empty();mark(237)
# Alternating holes. Keep 32 single-record objects while allocating 33 records.
stage('E');start(1);put('0AC10H',32)
label('PAIRS');put('OWNER',1);chk('ALLOC');put('OWNER',2);chk('ALLOC');a('LD HL,0AC10H','DEC (HL)','JR NZ,PAIRS')
put('OWNER',1);chk('FREEALL');info(65472-32-6-4,6,4,32,32)
size(4097);chk('ALLOC');current();info(65472-65-6-5,6,5,33,65)
word('0AC10H',0)
label('FRAG');a('LD HL,(0AC10H)','LD (OFFSET),HL','LD A,H','XOR L','LD (0B000H),A');chk('WRITE')
a('LD HL,(0AC10H)','LD DE,128','ADD HL,DE','LD (0AC10H),HL','LD DE,4224','OR A','SBC HL,DE','JR NZ,FRAG')
offset(4097);chk('WRITE',True);chk('READ',True);put('NEWHO',3);chk('TRANSFER');chk('QUERY',True);current();chk('QUERY',True);put('OWNER',3)
word('0AC10H',0);label('FRREAD');a('LD HL,(0AC10H)','LD (OFFSET),HL');chk('READ')
a('LD HL,(0AC10H)','LD A,H','XOR L','LD DE,0B000H','LD B,A','LD A,(DE)','CP B','JP NZ,BAD','LD DE,128','ADD HL,DE','LD (0AC10H),HL','LD DE,4224','OR A','SBC HL,DE','JR NZ,FRREAD')
chk('FREE');chk('QUERY',True);info(65472-32-6-4,6,4,32,32);put('OWNER',2);chk('FREEALL');empty();mark(238)
stage('F');start(1);size(65471*128);chk('ALLOC',True);empty();mark(239)
size(65470*128);chk('ALLOC');current();info(0,1,1,1,1)
offset(65470*128-1);put('0B000H',73);chk('WRITE');size(1);chk('ALLOC',True);put('0B000H',0);chk('READ')
a('LD A,(0B000H)','CP 73','JP NZ,BAD');chk('FREEALL');empty();mark(240)
# Exact matched pooling workload.
stage('G');start(1);word('0AC10H',0)
label('MATCH');a('LD A,(0AC10H)','AND 15','LD A,1','JR NZ,ORDINARY','INC A');label('ORDINARY');a('LD (OWNER),A');chk('ALLOC');iterate('MATCH',2880)
info(65472-2880-240-180,240,180,2880,2880)
put('OWNER',1);mark(241);chk('FREEALL');mark(242);info(65472-540,180,180,180,180)
put('OWNER',2);chk('FREEALL');empty();mark(243);save('edge')
