from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
if sys.argv[2]=='bulk':
    p=P('core.mac')
    s=p.read_text().replace('        LD A,127\n        LD (OWN),A','        NOP\n        NOP\n        LD (OWN),A')
    p.write_text(s)
    p=P('services.mac')
    s=p.read_text().replace('LD A,127','LD A,(LASTID)')
    s=s[:s.index('FREEALL:')]+(root/'bulk.mac').read_text()+s[s.index('INFO:'):]
    s=s.replace('        LD A,(MODE)\n        CP 3\n        LD A,128\n        JR NZ,MAXPART\n','')
    s=s.replace('        DS 0B82H-$','')
    p.write_text(s)
    p=P('dispatch.mac')
    s=p.read_text().replace('MAKE:   PUSH BC','''MAKE:   LD A,(WIDTH)
        SUB B
        INC A
        LD (LASTID),A
        PUSH BC''').replace('        LD A,(WIDTH)\n        SUB B\n        INC A\n        JP STAMP','        LD A,(LASTID)\n        JP STAMP').replace('        JP KA','        LD A,(LASTID)\n        JP KA')
    p.write_text(s)
    p=P('gen.py')
    s=p.read_text().replace("constants['GLEN']",f"constants['KLIMIT']={0x57dc if rc else 0x57f0}\n constants['GLEN']",1).replace(" assert sym['DISPATCH']==0x800+1061"," assert sym['DISPATCH']==sym['DATA0']+163").replace('data[1061:-1]',"data[sym['DISPATCH']-2048:-1]").replace('0x7b0','0x7c6').replace('0xfb0','0xfc6')
    p.write_text(s)
    if not rc:
     p=P('cp.mac')
     p.write_text(p.read_text().replace('0FB0H','0FC6H'))
p=P('dispatch.mac')
s=p.read_text()
s=s[:s.index('        LD HL,WINDOW+96')]+'''        CALL FREEALL
        JR C,STOPX
'''+s[s.index('        XOR A\n        LD (ACTIVE)',s.index('DEPTHX:')):]
k=s.index('        LD HL,SHADOW',s.index('RECOVER:'))
s=s[:s.index('        LD HL,SHADOW',k+1)]+s[s.index('        LD HL,(OLDX)',k):]
p.write_text(s)
s=s.replace('        LD (COUNTER),HL\n','').replace('COUNTER: DW 0\n','').replace('LD HL,(COUNTER)','LD HL,HISTORY')
s=s.replace('        CALL FREEALL\n        JR C,STOPX','''        LD HL,WINDOW+96
        LD (HL),0A5H
        PUSH HL
        CALL FREEALL
        POP HL
        JR C,STOPX
        LD A,(HL)
        CP 0A5H
        JR NZ,STOPX''')
p.write_text(s)
# Extend the full-occupancy verifier after serial 259 has been freed.
exec(P('../guest.py').read_text().split('start(1);stage')[0])
start(1);chk('ALLOC') # 260
put('OWNER',2);chk('RESERVE') # 261
put('OWNER',1);chk('ALLOC') # 262
put('OWNER',2);word('SIZE',0xfe80);put('SIZE+2',127);chk('ALLOC') # 263
put('OWNER',1);chk('FREEALL')
word('SIZE',256);put('SIZE+2',0);chk('ALLOC');current() # 264 in two holes
word('LENGTH',256);put('VALUE',39);chk('FILL')
put('NEWHO',2);chk('TRANSFER');current() # 265
chk('FREEALL');put('OWNER',2);chk('READ')
a('LD HL,0B000H','LD B,0')
label('BYTES');a('LD A,(HL)','CP 39','JP NZ,BAD','INC HL','DJNZ BYTES')
ref(261);chk('QUERY');ref(263);chk('QUERY')
ref(265);put('NEWHO',1);chk('TRANSFER');put('OWNER',1);chk('FREEALL')
put('OWNER',2);ref(261);chk('QUERY');ref(263);chk('QUERY');chk('FREEALL')
start(1);chk('ALLOC');current();put('VALUE',73);word('LENGTH',128);chk('FILL')
word('SIZE',256);chk('RESIZE');chk('READ')
a('LD A,(0B000H)','CP 73','JP NZ,BAD')
chk('FREE');word('SIZE',0);put('SIZE+2',128);chk('ALLOC');chk('FREEALL')
mark(246)
start(1);chk("ALLOC");put("OWNER",2);put("0AC10H",254);label("FILLUP")
chk("ALLOC");a("LD HL,0AC10H","DEC (HL)","JR NZ,FILLUP");current()
for owner in (3,1,2):
 put("OWNER",owner);mark(247);chk("FREEALL");mark(248)
 put("OWNER",2);chk("QUERY",owner==2)
word("SIZE",0);put("SIZE+2",128);chk("ALLOC");chk("FREEALL");mark(249)
p=P('edge.mac')
p.write_text(p.read_text().replace('DONEH:', '\n'.join(out)+'\nDONEH:'))
