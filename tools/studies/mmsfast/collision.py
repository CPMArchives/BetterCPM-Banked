"""Exercise equal low bytes and mark ten repeated reads of object 224."""
from pathlib import Path as P
exec(P('../guest.py').read_text())
stage('G');start(1)
put('0AD03H',224);label('ADDOBJ');chk('ALLOC')
a('LD HL,0AD03H','DEC (HL)','JP NZ,ADDOBJ')
ref(224);put('VALUE',92);chk('FILL')
put('0AD03H',10);mark(246);label('RLOOP');chk('READ')
a('LD A,(0B000H)','CP 92','JP NZ,BAD','LD HL,0AD03H','DEC (HL)','JP NZ,RLOOP')
mark(247)
# 33 transfers of object 2 produce serial 257. Toggle owner 2 and 1.
ref(2)
for i in range(33):
 put('NEWHO',2-i%2);chk('TRANSFER');current();put('OWNER',2-i%2)
ref(257);put('VALUE',68);chk('FILL')
put('OWNER',1);ref(1);put('VALUE',36);chk('FILL')
# Transfer slot 3 twice to 259. Leave 1 and 257 live.
ref(3);put('NEWHO',2);chk('TRANSFER');current();put('OWNER',2)
put('NEWHO',1);chk('TRANSFER');put('OWNER',1)
ref(259);chk('QUERY');ref(3);chk('QUERY',True)
for owner,num,val in [(1,1,36),(2,257,68)]:
 put('OWNER',owner);ref(num);chk('READ')
 a('LD A,(0B000H)',f'CP {val}','JP NZ,BAD')
 for delta in (256,65536,16777216):
  ref(num+delta);chk('QUERY',True)
ref(257);chk('FREE');chk('QUERY',True);put('OWNER',1);chk('FREEALL')
chk('INFO');a('LD A,(AVAIL+2)','CP 1','JP NZ,BAD');mark(248)
save('start')
p=P('run.py')
s=p.read_text()
p.write_text(s[:s.index('  for n in range(2):')]+"  run('big','PASS 64512')\n"+s[s.index("  print('PASS',tag"):])
