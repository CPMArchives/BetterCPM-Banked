from pathlib import Path as P
import sys
root = P(__file__).resolve().parent
exec(P('../guest.py').read_text().split('start(1);stage')[0])
p=P('dispatch.mac')
s=p.read_text().replace('TEMPLATE:',(root/'exit.mac').read_text()+'TEMPLATE:')
s=s.replace('EVEN:   EX DE,HL','''EVEN:   EX DE,HL
        PUSH DE
        LD HL,ENTRYX
        LD DE,OVERLAY
        LD BC,6
        LDIR
        LD HL,(0FD07H)
        LD (OLDX),HL
        LD HL,OVERLAY
        LD (0FD07H),HL
        POP DE''')
s=s.replace('        JP RESTORE\nBUSY:', '''        LD HL,(OLDX)
        LD (0FD07H),HL
        JP RESTORE
BUSY:''')
p.write_text(s)
p=P('gen.py')
s=p.read_text().replace('0x740','0x7b0').replace('0xf40','0xfb0')
s=s.replace('  body,sy=', '''  if '@image' in text:
   high,_=asm('high',values(dict(GATE=gate,DISPATCH=sym['DISPATCH'],OVERLAY=overlay))+origin(0xc000)+Path('hi.mac').read_text(),0xc000)
   rows=['        DB '+','.join(map(str,high[i:i+12])) for i in range(0,len(high),12)]
   text=text.replace('@image','\\n'.join(rows)).replace('@length',str(len(high)))
  body,sy=''')
p.write_text(s)
P('hi.mac').write_text((root/'client.mac').read_text())
if sys.argv[1]=='cp':
    p=P('cp.mac')
    p.write_text(p.read_text().replace('0F40H','0FB0H'))
stage('A');start(2);chk('ALLOC');current();put('VALUE',73);word('LENGTH',128);chk('FILL')
save('start')
stage('B')
a('LD A,(0FD06H)','CP 0C3H','JP NZ,BAD','LD HL,(0FD07H)','LD (0C802H),HL')
start(1);chk('ALLOC');current()
a('LD A,(0AA30H)','SUB 2','LD (0C800H),A')
put('VALUE',91);chk('FILL')
# Second pass grows to 255 objects. Last object belongs to a surviving owner.
a('LD A,(0C800H)','OR A','LD A,1','JR Z,SMALL','LD A,252')
label('SMALL');a('LD (0AC10H),A');label('MORE')
chk('ALLOC');a('LD HL,0AC10H','DEC (HL)','JR NZ,MORE')
put('OWNER',2);chk('ALLOC');put('OWNER',1)
a('LD HL,CODEH','LD DE,0C000H','LD BC,@length','LDIR',
  'LD A,076H','LD (0103H),A','JP 0C000H')
label('CODEH');out.append('@image')
save('bench')
stage('C');start(2);ref(1);chk('QUERY');word('LENGTH',128);chk('READ')
a('LD HL,0B000H','LD B,128')
label('CHECKH')
a('LD A,(HL)','CP 73','JP NZ,BAD','INC HL','DJNZ CHECKH')
ref(4);a('CALL QUERY','JR C,LARGE')
put('OWNER',1);ref(2);chk('QUERY',True);ref(3);chk('QUERY',True)
put('OWNER',2);ref(4);chk('FREE');mark(244);a('JP DONEH')
label('LARGE')
ref(258);chk('QUERY');put('OWNER',1);ref(5)
label('DEAD');chk('QUERY',True)
a('LD HL,(0AA30H)','INC HL','LD (0AA30H),HL','LD DE,258','OR A','SBC HL,DE','JR NZ,DEAD')
put('OWNER',2);chk('FREEALL');word('SIZE',0);put('SIZE+2',128)
chk('ALLOC');current();chk('QUERY');chk('FREEALL');mark(245)
label('DONEH');save('edge')
p=P('run.py')
s=p.read_text().replace("   run('q5check','MMS PASS')\n   run('mmspages','MMS PASS')","   for mode in range(2):\n    run('q5check')\n    run('mmspages','MMS PASS')")
p.write_text(s)
