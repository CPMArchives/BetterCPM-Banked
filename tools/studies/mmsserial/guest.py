from pathlib import Path as P
import sys
f=sys.argv[1]=='F'
cap=236 if f else (238 if sys.argv[1]=='G24' else 224)
out=[]
def a(*ss):out.extend('        '+s for s in ss)
def label(s):out.append(s+':')
def put(k,i):a('LD A,'+str(i),f'LD ({k}),A')
def word(k,i):a('LD HL,'+str(i),f'LD ({k}),HL')
def chk(op,fail=False):a('CALL '+op,'JP '+('NC' if fail else 'C')+',BAD')
def mark(i):a(f'LD A,{i}','OUT (115),A')
def stage(i):put('FAILED+8',ord(i))
def start(i):
 put('OWNER',i);word('SIZE',128);put('SIZE+2',0);word('OFFSET',0);put('OFFSET+2',0);word('LENGTH',1);word('BUF','0B000H')
def ref(i):
 word('0AA30H',i&65535);word('0AA32H',i>>16)
def current():
 for i in (0,2):a(f'LD HL,({43576+i})',f'LD ({43568+i}),HL')
def save(k):
 P(k+'.mac').write_text('\n'.join(out)+'\n')
 out.clear()
start(1);stage('A');mark(210);chk('ALLOC');mark(211)
ref(1);put('VALUE',45);chk('FILL')
put('0AD00H',cap-1);label('MORE');chk('ALLOC');a('LD HL,0AD00H','DEC (HL)','JP NZ,MORE')
chk('ALLOC',True);save('start')
stage('B');start(1)
for i,j in [(1,212),(cap,214)]:
 ref(i);mark(j);chk('QUERY');mark(j+1)
ref(1);chk('READ');a('LD A,(0B000H)','CP 45','JP NZ,BAD')
put('NEWHO',2);chk('TRANSFER');chk('QUERY',True);put('OWNER',2);current();chk('QUERY');put('NEWHO',1);chk('TRANSFER');put('OWNER',1);ref(1);chk('QUERY',True);current();chk('QUERY');chk('FREEALL')
word('SIZE',0);put('SIZE+2',128);chk('ALLOC');current();chk('QUERY');chk('FREEALL')
save('bench')
stage('C');start(20);word('0AD00H',0);mark(220)
label('CHURN');chk('ALLOC');current()
a('LD HL,(0AD00H)','INC HL','LD (0AD00H),HL')
if f:a('LD DE,(0AA30H)','OR A','SBC HL,DE','JP NZ,BAD')
chk('FREE')
a('LD HL,(0AD00H)','INC HL','LD A,H','OR L','JP NZ,CHURN')
mark(221);stage('D')
if f:
 chk('ALLOC',True);chk('RESERVE',True);chk('FREEALL');chk('ALLOC',True)
 put('OWNER',21);chk('ALLOC');current();put('NEWHO',20);chk('TRANSFER',True);chk('QUERY');chk('FREEALL')
 put('OWNER',20);a('LD C,14');chk('COMMON');chk('ALLOC');ref(1);chk('QUERY')
else:
 chk('ALLOC');current()
 if sys.argv[1]=='G24':a('LD A,(0AA32H)','DEC A','JP NZ,BAD')
 else:a('LD HL,(0AA32H)','DEC HL','LD A,H','OR L','JP NZ,BAD')
 put('OWNER',21);chk('ALLOC');chk('FREEALL');put('OWNER',20);chk('QUERY')
put('VALUE',33);chk('FILL')
ref(1 if f else cap+4)
put('VALUE',77);chk('FILL',not f)
current() if f else ref(cap+4+65535)
chk('READ');a('LD A,(0B000H)','CP '+str(77 if f else 33),'JP NZ,BAD')
chk('FREEALL');mark(222);save('edge')
