# Additional controlled timings and exhaustion regression, inserted into guest generator.
def extra(s,variant):
 if variant!='base':
  # Last slot freed inside the added run, leaving exactly one extent entry.
  # Two runs then cannot fit. Reuse the hole with a one-run replacement.
  s=s.replace("ref(4590);chk('QUERY');chk('FREEALL')","""ref(4590);chk('QUERY');ref(3001);chk('FREE')
size(129);chk('ALLOC',True)
info(65472-12960-1709-255-255,255,255,4589,4589)
ref(4590);chk('QUERY');size(128);chk('ALLOC');chk('QUERY');current();chk('QUERY')
info(65472-12960-1710-255-255,255,255,4590,4590)
chk('FREEALL')""")
 return s.replace("mark(243);save('edge')","""mark(243)
stage('H');start(1);word('0AC10H',0);mark(246)
label('SIMPLE');chk('ALLOC');iterate('SIMPLE',1024);mark(247)
chk('FREEALL');mark(248);empty()
# Vary size without writing. Clean up under one owner.
word('0AC10H',0);mark(249)
label('VARY')
a('LD HL,(0AC10H)','LD A,L','AND 7','ADD A,A','LD E,A','LD D,0','LD HL,SIZES','ADD HL,DE','LD E,(HL)','INC HL','LD D,(HL)','LD (SIZE),DE')
chk('ALLOC');iterate('VARY',1024);mark(250);chk('FREEALL');mark(251);empty()
# Reuse slot with a different length. Check queries at a 16-bit carry.
stage('I');start(1)
for n in [127,128,129,65535,65536,65537]:
 size(n);chk('ALLOC');current();chk('QUERY')
 a('LD HL,(0AA1BH)',f'LD DE,{n&65535}','OR A','SBC HL,DE','JP NZ,BAD','LD A,(0AA1DH)',f'CP {n>>16}','JP NZ,BAD')
 offset(n-1);put('0B000H',72);chk('WRITE');put('0B000H',0);chk('READ')
 a('LD A,(0B000H)','CP 72','JP NZ,BAD')
 offset(n);chk('READ',True);chk('FREE');chk('QUERY',True)
empty();mark(252);save('edge')""")
