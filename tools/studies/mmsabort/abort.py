from pathlib import Path as P
import sys

root = P(__file__).resolve().parent
exec(P('../guest.py').read_text().split('start(1);stage')[0])
dispatch = P('dispatch.mac')
dispatch.write_text(dispatch.read_text().replace('TEMPLATE:', (root/'recover.mac').read_text()+'TEMPLATE:'))
P('hi.mac').write_text((root/'high.mac').read_text())
gen = P('gen.py')
gen.write_text(gen.read_text().replace('  body,sy=', '''  if '@image' in text:
   high,_=asm('high',values(dict(GATE=gate,DISPATCH=sym['DISPATCH'],RECOVER=sym['RECOVER']))+origin(0xc000)+Path('hi.mac').read_text(),0xc000)
   rows=['        DB '+','.join(map(str,high[i:i+12])) for i in range(0,len(high),12)]
   text=text.replace('@image','\\n'.join(rows)).replace('@length',str(len(high)))
   text=text.replace('        DI','        JP INIT\\n        JP LANDED\\nINIT:   DI',1)
  body,sy='''))

# Keep a second owner's data at the start of the mapped page.
start(2);chk('ALLOC');current();put('VALUE',73);word('LENGTH',128);chk('FILL')
save('start')
for client,mode,serial in [('bench',0,2),('edge',1,4)]:
    stage('A');start(1);chk('ALLOC');current();put('VALUE',91);chk('FILL')
    chk('ALLOC');ref(serial)
    put('0AC00H',mode);put('0AC01H',0);put('0AF80H',37)
    a('LD HL,CODEH','LD DE,0C000H','LD BC,@length','LDIR','JP 0C000H')
    label('CODEH');out.append('@image')
    label('LANDED')
    a('JP C,BAD','LD A,(0AC01H)','OR A','JP NZ,BAD')
    mark(241)
    # Verify restored workspace before entering ordinary MMS dispatch again.
    a('LD HL,WINDOWVAL','LD DE,0AB00H','LD B,128')
    label('COMPAREH')
    a('LD A,(DE)','CP (HL)','JP NZ,BAD','INC HL','INC DE','DJNZ COMPAREH')
    put('OWNER',1);mark(242)
    stage('B')
    for i in (serial,serial+1):
        ref(i);chk('QUERY',True)
    start(2);ref(1);word('LENGTH',128);chk('READ')
    a('LD HL,0B000H','LD B,128')
    label('CHECKH')
    a('LD A,(HL)','CP 73','JP NZ,BAD','INC HL','DJNZ CHECKH',
      'LD A,(0AF80H)','CP 37','JP NZ,BAD')
    if mode:
        chk('FREEALL');word('SIZE',0);put('SIZE+2',128)
        chk('ALLOC');current();chk('QUERY');chk('FREEALL')
    save(client)
    path=P(client+'.mac')
    path.write_text(path.read_text().replace('WINDOWVAL','0FE31H' if sys.argv[1]=='rc' else '0FF4FH'))
