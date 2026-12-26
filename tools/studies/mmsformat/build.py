from pathlib import Path as P
import sys,re
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
D=sys.argv[1]=='D'
# source offset, width, zero extension
h=(48,4,0); off=(8,3,1); size=(5,3,1); count=(14,2,0); wide=(14,2,2)
io=[h,off,count,(16,2,0)]
forms=[([size],56,4),([h],0,0),(io,0,0),(io,0,0),([h,off,wide,(4,1,0)],0,0),
 ([h,(52,4,0),off,(11,3,1),wide],0,0),([h],18,9),([h,size],0,0),([size],56,4),
 ([h,(1,1,0)],56,4),([],18,27),([],0,0),([],18,4),([h,off,count],18,2)]
lengths=[]; meta=[]; stream=[]
for i,(fields,r,n) in enumerate(forms):
 seq=[]
 for pos,w,z in fields:seq+=list(range(pos,pos+w))+[255]*z
 l=192 if i in (2,3) else 2+len(seq)+n if D else 64
 lengths.append(l)
 meta.extend([l,len(stream),r,n])
 if bytes(seq+[254]) in bytes(stream):meta[-3]=bytes(stream).index(bytes(seq+[254]))
 else:stream+=seq+[254]
print('layouts',lengths,flush=True)
def db(x):return '\n        '.join('DB '+','.join(map(str,x[i:i+12])) for i in range(0,len(x),12))
p=P('prefix.mac')
s=p.read_text()
p.write_text('''PRECHECK:
        LD (PACKET+1),DE
        LD HL,191
        ADD HL,DE
        LD (PKLAST+1),HL
        LD HL,64
        ADD HL,DE
        LD (BUFWR+1),HL
        LD (BUFRD+1),HL
        OR A
        RET
'''+s[s.index('MOVER:'):])
p=P('dispatch.mac')
s=p.read_text()
a=s.index('        LD A,D\n        CP 0AAH',s.index('API:'))
b=s.index('        CP 12',a)
s=s[:a]+'''        CALL DECODE
        JR C,REFUSED
        LD A,C
'''+s[b:]
s=s.replace('PACKET: LD HL,0AA00H','''PACKET: LD HL,0AA00H
        LD HL,WBUF
        LD A,(PUB)
        OR A
        JR NZ,INPUT
        LD HL,0AA00H
INPUT:''')
s=s.replace('INFO:   LD HL,LIVE\n        LD DE,0AA12H','''INFO:   LD HL,LIVE
        LD DE,WBUF+18
        LD A,(PUB)
        OR A
        JR NZ,INFOP
        LD DE,0AA12H
INFOP:''')
s=re.sub('0AA(3[0248]|1[2456A])H',lambda m:'WBUF+'+str(int(m[1],16)),s).replace('INFOP:', 'INFOP:').replace('LD DE,WBUF+18\nINFOP:', 'LD DE,0AA12H\nINFOP:')
s=s.replace('ENDCALL:PUSH AF','''ENDCALL:PUSH AF
        JR C,NOOUT
        LD A,(PUB)
        OR A
        CALL NZ,EMIT
NOOUT:''')
s=s.replace('API:    LD (SIX+2),IX','''API:    XOR A
        LD (EMIT+1),A
        LD (SIX+2),IX''')
s=s.replace('TEMPLATE:', '''DECODE: LD A,D
        CP 090H
        RET C
        LD HL,0FCFEH
        SBC HL,DE
        RET C
        LD (BASEX+1),DE
        LD A,(DE)
        LD B,A
        INC DE
        LD A,(DE)
        INC DE
        CP 14
        JR NC,INVALIDX
        LD C,A
        ADD A,A
        ADD A,A
        LD L,A
        LD H,0
        PUSH DE
        LD DE,FORM
        ADD HL,DE
        POP DE
        LD A,(HL)
        CP B
        JR NZ,INVALIDX
        PUSH HL
        LD H,0
        LD L,B
        ADD HL,DE
        DEC HL
        DEC HL
        DEC HL
        LD A,H
        POP HL
        JR C,INVALIDX
        CP 0FDH
        JR NC,INVALIDX
        INC HL
        LD A,(HL)
        INC HL
        LD (RESULT+1),HL
        LD L,A
        LD H,0
        PUSH DE
        LD DE,FIELDS
        ADD HL,DE
        POP DE
        LD A,(0B820H)
        LD (WBUF),A
NEXTX:  LD A,(HL)
        INC HL
        CP 254
        JR Z,FINX
        JR NC,ZEROX
        PUSH HL
        PUSH BC
        LD HL,WBUF
        LD C,A
        LD B,0
        ADD HL,BC
        LD A,(DE)
        LD (HL),A
        POP BC
        POP HL
        INC DE
        JR NEXTX
ZEROX:  LD A,(DE)
        INC DE
        OR A
        JR Z,NEXTX
INVALIDX: SCF
        RET
RESULT: LD HL,0
        RET
FINX:   LD (DESTX+1),DE
        CALL RESULT
        LD A,(HL)
        INC HL
        LD (SRCX+1),A
        LD A,(HL)
        LD (EMIT+1),A
BASEX:  LD DE,0
        OR A
        RET
EMIT:   LD A,0
        OR A
        RET Z
        LD C,A
        LD B,0
SRCX:   LD HL,0
        LD H,0
        LD DE,WBUF
        ADD HL,DE
DESTX:  LD DE,0
        LDIR
        RET
FORM:   '''+db(meta)+'\nFIELDS: '+db(stream)+'''
WBUF:   DS 60,0
TEMPLATE:''')
p.write_text(s)
a=s.index('EMIT:'); b=s.index('FORM:')
q=P('prefix.mac')
q.write_text(q.read_text().replace('        DS 0400H',s[a:b]+'        DS 0400H'))
p.write_text(s[:a]+s[b:])
# The guest workload retains its own variables at AA00. Construct each
# independent wire request at ADF9 (deliberate page crossing).
guest='''MAKE:   LD A,(0AA00H)
        LD (0B820H),A
        LD A,C
        LD (0ADFAH),A
        CP 14
        JR C,KNOWN
        LD A,10
KNOWN:  ADD A,A
        ADD A,A
        LD L,A
        LD H,0
        LD DE,FORMS
        ADD HL,DE
        LD A,(HL)
        LD (0ADF9H),A
        INC HL
        LD E,(HL)
        INC HL
        LD A,(HL)
        LD (OUTTO+1),A
        INC HL
        LD A,(HL)
        LD (OUTLEN+1),A
        LD D,0
        LD HL,SEQ
        ADD HL,DE
        LD DE,0ADFBH
NX:     LD A,(HL)
        INC HL
        CP 254
        JR Z,STOPF
        JR NC,ZF
        PUSH HL
        LD L,A
        LD H,0AAH
        LD A,(HL)
        POP HL
        JR ST
ZF:     XOR A
ST:     LD (DE),A
        INC DE
        JR NX
STOPF:  LD (OUTFROM+1),DE
        LD A,(0ADF9H)
        LD L,A
        LD H,0
        LD DE,0ADF9H
        ADD HL,DE
        LD (ENDADDR+1),HL
        LD (HL),05AH
        LD A,0A5H
        LD (0ADF8H),A
        RET
CHECKF: PUSH AF
ENDADDR: LD HL,0
        LD A,(HL)
        CP 05AH
        JP NZ,BAD
        LD A,(0ADF8H)
        CP 0A5H
        JP NZ,BAD
        POP AF
        OR A
        RET NZ
        PUSH AF
OUTLEN: LD BC,0
        LD A,C
        OR A
        JR Z,NONEF
OUTFROM: LD HL,0
OUTTO:  LD DE,0AA00H
        LDIR
NONEF:  POP AF
        RET
FORMS:  '''+db(meta)+'\nSEQ:    '+db(stream)+'\n'
p=P('gen.py')
s=p.read_text().replace("  body,sy=asm(name",'''  if name=='mix':
   text=text.replace("COMMON: ","COMMON: CALL MAKE\\n        ").replace("        LD A,C\\n        LD (0AA2FH),A\\n        LD DE,0AA00H","        LD DE,0ADF9H").replace("        POP AF\\n        OR A\\n        RET Z","        POP AF\\n        CALL CHECKF\\n        OR A\\n        RET Z")
   text=text.replace("IMAGE: DB 0",'''+repr(guest)+'''+"IMAGE: DB 0")
  body,sy=asm(name''')
p.write_text(s)
p=P('hi.mac')
s=p.read_text().replace('        LD C,13\n        CALL SENTINELS',f'''        LD HL,{13*256+lengths[13]}
        LD (0ADF9H),HL
        LD HL,0AA30H
        LD DE,0ADFBH
        LD BC,4
        LDIR
        LD HL,0AA08H
        LD BC,3
        LDIR
        XOR A
        LD (DE),A
        INC DE
        LD HL,0AA0EH
        LD BC,2
        LDIR
        LD A,05AH
        LD ({0xadf9+lengths[13]}),A
        LD A,0A5H
        LD (0ADF8H),A
        CALL SENTINELS''').replace('        LD A,C\n        LD (0AA2FH),A\n        LD DE,0AA00H','        LD DE,0ADF9H')
s=s.replace('        LD A,223','        LD A,223').replace('        LD A,250\n        OUT (115),A',f'''        LD A,250
        OUT (115),A
        LD A,({0xadf9+lengths[13]})
        CP 05AH
        JP NZ,FAILHI
        LD A,(0ADF8H)
        CP 0A5H
        JP NZ,FAILHI''',1)
a=s.index('        LD (0CC00H),SP')
s=s[:a]+s[a:].replace('0AA00H','0ADF9H').replace('0AA01H','0ADFAH').replace('0AA2FH','0ADFAH').replace('43520','44537')
p.write_text(s)
src=(P(__file__).parent.parent/'mmsabi/wrapper.mac').read_text().replace('@SELECT','LD (0AA01H),A').replace('@DROP','NZ').replace('@SUB','Z').replace('@TEXT','B unaffected').replace('LD (0AA00H),A',f'LD (0B820H),A\n        LD A,{lengths[10]}\n        LD (0AA00H),A')
with TemporaryDirectory() as t:P('wrap.bin').write_bytes(assemble(P(t),'z80asm','wrap',src,256)[0])
# MAP publishes its address before paging. The high client cross-checks DE.
p=P('dispatch.mac')
s=p.read_text().replace('EVEN:   EX DE,HL','''EVEN:   EX DE,HL
        LD HL,(DESTX+1)
        LD (HL),E
        INC HL
        LD (HL),D''')
p.write_text(s)
p=P('hi.mac')
s=p.read_text().replace('        LD A,250\n        OUT (115),A','''        LD A,250
        OUT (115),A
        POP AF
        PUSH AF
        OR A
        JR NZ,NOPTR
        LD HL,(0AE05H)
        SBC HL,DE
        JP NZ,FAILHI
NOPTR:''',1)
p.write_text(s)
# Reject short and overlong declarations before touching body or outputs.
cases=[(i,l+d,0xa100) for i,l in enumerate(lengths) for d in (-1,1)]
cases+=[(10,lengths[10],0xfcff),(10,lengths[10],0xfcfe),(10,lengths[10],0x8ffe),(14,2,0xa100),(255,2,0xa100)]
probes='''        LD A,1
        LD (0B820H),A
        LD HL,0A100H
        LD DE,0A101H
        LD BC,255
        LD (HL),0A5H
        LDIR
'''
for i,l,a in cases:
 # FCFF holds only the length byte.
 probes+=f'        LD HL,{i*256+l}\n        LD DE,{a}\n        CALL REJECT\n'
probes+='''        LD HL,0A102H
        LD B,254
STILL:  LD A,(HL)
        CP 0A5H
        JP NZ,FAIL
        INC HL
        DJNZ STILL
        LD A,208
        OUT (115),A
'''
src=src.replace('        LD A,1\n',probes+'        LD A,1\n',1).replace('GOOD:','''REJECT: LD A,L
        LD (DE),A
        LD A,E
        CP 255
        JR Z,ONLY
        INC DE
        LD A,H
        LD (DE),A
        DEC DE
ONLY:   LD C,190
        CALL 5
        OR A
        JP Z,FAIL
        RET
GOOD:''')
# Save the original vector before the malformed tests, also on failure.
src=src.replace('        LD SP,0B000H','        LD SP,0B000H\n        LD HL,(6)\n        LD (OLD+1),HL')
with TemporaryDirectory() as t:P('wrap.bin').write_bytes(assemble(P(t),'z80asm','wrap',src,256)[0])
import os
if os.getenv('LOW')=='1':
 p=P('mixsrc.mac')
 p.write_text(p.read_text().replace('0B0','060').replace('0B2','062'))
 print('low payloads 6000 and 6200')
