from pathlib import Path as P
import sys
fast=sys.argv[1]!='control'
s=P('../guest.py').read_text()
def verify(value):
 chk('READ');a('LD A,(0B000H)',f'CP {value}','JP NZ,BAD')
def timed(first,i,count):
 ref(first);put('0AD03H',count);mark(i);label('Q'+str(i))
 chk('QUERY');a('LD HL,(0AA30H)','INC HL','LD (0AA30H),HL','LD HL,0AD03H','DEC (HL)','JP NZ,Q'+str(i));mark(i+1)
# Use the same 224-object sequence in both builds, then fill all slots separately.
exec(s)
if fast: P('start.mac').write_text(P('start.mac').read_text().rsplit('        CALL ALLOC',1)[0])
stage('E');start(1)
timed(1,232,224)
ref(224);put('NEWHO',2);chk('TRANSFER');chk('QUERY',True)
put('OWNER',2);current();chk('QUERY');put('NEWHO',1);chk('TRANSFER')
put('OWNER',1);ref(224);chk('QUERY',True);ref(226);mark(234);chk('QUERY');mark(235)
ref(1);verify(45);chk('FREEALL')
word('SIZE',0);put('SIZE+2',128);chk('ALLOC');current();chk('QUERY');chk('FREEALL')
save('bench')
# After the original churn guest the last serial is 224+3+65535+2.
cap=255 if fast else 224
base=224+3+65535+2
stage('F');start(3);put('0AD03H',cap);label('FILLUP');chk('ALLOC')
a('LD HL,0AD03H','DEC (HL)','JP NZ,FILLUP')
chk('ALLOC',True);chk('RESERVE',True)
timed(base+1,242,224)
timed(base+1,236,cap)
ref(base+cap);mark(238);chk('QUERY');mark(239)
if not fast:
 ref(base+cap);word("SIZE",256);chk("RESIZE",True);ref(base+2);chk("FREE");word("SIZE",128);ref(base+cap)
put('VALUE',91);chk('FILL');ref(base+1);put('VALUE',29);chk('FILL')
ref(base+cap);verify(91);word('SIZE',256);chk('RESIZE');verify(91)
word('OFFSET',128);put('VALUE',63);chk('FILL');verify(63);word('OFFSET',0)
word('SIZE',0);put('SIZE+2',128);chk('RESIZE',True);verify(91)
ref(base+1);verify(29)
ref(base+cap);chk('FREE');chk('QUERY',True);word('SIZE',128);put('SIZE+2',0)
chk('ALLOC');chk('QUERY',True);current();chk('QUERY')
put('OWNER',4);chk('QUERY',True);put('OWNER',3);chk('FREEALL')
chk('INFO');a('LD A,(AVAIL+2)','CP 1','JP NZ,BAD');mark(240)
p=P('edge.mac')
p.write_text(p.read_text()+'\n'.join(out)+'\n')
