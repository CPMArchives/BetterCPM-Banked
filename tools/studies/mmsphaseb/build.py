from pathlib import Path as P
import os
base=P('../../mmsphaseb')
rc=P.cwd().name=='rc'
p=P('dispatch.mac')
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def splice(a,b,r):
 global s
 i=s.index(a);j=s.index(b,i)
 old=s[i:j]
 s=s[:i]+r+s[j:]
 return old
def err(k):return f'LD A,{k}\n        LD (STATUS),A\n        '
# Move parsing to the dynamically sized service tail. Keep private boot dispatch.
decoder=splice('DECODE:','FORM:','')
s+='\n'+(base/'extra.mac').read_text()+'\n'+decoder
edit('        LD A,(0B820H)','        LD A,(SESSIONX)')
edit('DECODE: LD A,D','DECODE: '+err(3)+'LD A,D')
edit('        CP 14\n        JR NC,INVALIDX\n        LD C,A','''        LD C,A
        LD A,1
        LD (STATUS),A
        LD A,C
        CP 14
        JP NC,INVALIDX
        CP 10
        JR NZ,DLEN
        LD A,B
        CP 4
        JP Z,DETAILE
DLEN:   LD A,2
        LD (STATUS),A
        LD A,C''')
edit('        CP B\n        JR NZ,INVALIDX','        CP B\n        JP NZ,INVALIDX\n        '+err(3).rstrip())
if rc: edit('        EX DE,HL\n        LD (PARSEBC+1),BC','        EX DE,HL\n        '+err(4)+'LD (PARSEBC+1),BC')
else: edit('        PUSH BC\n        LD A,C\n        CALL PARSE','        '+err(4)+'PUSH BC\n        LD A,C\n        CALL PARSE')
edit('INVALIDX: SCF','DETAILE: LD A,(SESSIONX)\n        LD (OWNER),A\n        JP DETAILX\nINVALIDX: SCF')
# Maintain the simulation-only BOOT path and isolate it from public authority.
edit('INFO:   LD HL,IVERSION','INFO:   LD A,(DETAIL)\n        OR A\n        JP NZ,REPT\n        LD HL,IVERSION')
splice('        LD L,(IY+0)\n        LD H,030H','ABANDON:', '''        CALL ROWADD
        POP BC
        JP ALLKEEP
''')
edit('        LD A,(BROKEN)\n        OR A\n        JR NZ,REFUSED','''        XOR A
        LD (DETAIL),A
        LD A,13
        LD (STATUS),A
        LD A,(BROKEN)
        OR A
        JP NZ,REFUSED
        LD A,7
        LD (STATUS),A''')
edit('        LD A,D\n        OR E\n        JR NZ,REFUSED','''        LD A,D
        OR E
        JR NZ,REFUSED''')
edit('        LD A,B\n        CP 14\n        JR NZ,REFUSED\n        JP LEND','''        LD A,B
        CP 14
        JR NZ,REFUSED
        LD A,(SESSIONX)
        LD HL,OWNER
        CP (HL)
        JP Z,LEND
        LD A,6
        LD (STATUS),A''')
edit('LOOK:   LD A,(DP)','LOOK:   '+err(5)+'LD A,(DP)')
edit('NORMAL: CALL LOOK\n        RET C','NORMAL: CALL LOOK\n        RET C\n        '+err(7).rstrip())
edit('CHECKR: CALL NORMAL\n        RET C','CHECKR: CALL NORMAL\n        RET C\n        '+err(4).rstrip())
edit('READY:  LD HL,HISTORY','READY:  '+err(10)+'LD HL,HISTORY')
edit('ALLOC:  CALL READY\n        RET C','ALLOC:  CALL READY\n        RET C\n        '+err(4).rstrip())
edit('        LD (NEED),HL\n        LD (RREQUEST),HL','        '+err(9)+'LD (NEED),HL\n        LD (RREQUEST),HL')
edit('TRANSFER: CALL NORMAL','''TRANSFER: LD A,(PUB)
        OR A
        JR Z,VALIDT
        CALL BIND
        RET C
VALIDT: CALL NORMAL''')
edit('USERIO: LD HL,(BUF)','USERIO: PUSH AF\n        '+err(3)+'POP AF\n        LD HL,(BUF)')
edit('OPEN:   JP CHKMAP','OPEN:   '+err(3)+'JP CHKMAP')
edit('        LD A,(OFFSET)\n        AND 127\n        LD (DELTA),A','        '+err(11)+'LD A,(OFFSET)\n        AND 127\n        LD (DELTA),A')
edit('        LD (BROKEN),A\nUNWIND:', '        LD (BROKEN),A\n        '+err(13).rstrip()+'\nUNWIND:')
# Preserve the carry-to-status conversion across restoration of the borrowed stack.
edit('REGS:   PUSH AF','''REGS:   PUSH AF
        JR C,STFAIL
        XOR A
        LD (STATUS),A
STFAIL:''')
edit('        LD SP,(SAVED)\n        LD HL,'+str(64916 if rc else 65525)+'\n        PUSH HL','''        LD A,(STATUS)
        LD B,A
        XOR A
        LD SP,(SAVED)
        LD HL,RETSTATUS
        PUSH HL''')
splice('RETURNX:', 'FORM:', '''RETURNX:LD A,(STATUS)
        LD B,A
        LD A,(ACTIVE)
        OR A
        JR Z,RESUME
        XOR A
        JR SEND
RESUME: LD A,(IFFOLD)
        OR A
SEND:   LD SP,(SAVED)
        LD HL,RETSTATUS
        LD A,APP
        JP GATE+3
''')
# Payload failure once validation has succeeded.
edit('FINDU:  CALL NORMAL\n        RET C','FINDU:  CALL NORMAL\n        RET C\n        '+err(12).rstrip())
s='RETSTATUS EQU '+str(0xfe1b if rc else 0xffe5)+'\n'+s
if rc:
 edit('PRESAVE:LD HL,(0FBFDH)','PRESAVE:LD A,(0FD8BH)\n        LD (IFFOLD),A\n        LD HL,(0FBFDH)')
else:
 edit('API:    EXX','API:    LD A,(0FFE9H)\n        LD (IFFOLD),A\n        EXX')
 edit('GO:     LD A,D\n        CP 0A2H\n        JP NZ,LEND','GO:     NOP')
p.write_text(s)
p=P('gen.py')
s=p.read_text()
edit('assert 0<minimum<=384','assert 0<minimum<=2200')
edit('assert 128<minimum<=256',r"""pinned=(57+(minimum+127)//128)*128
 f=Path('start.mac')
 head,rest=f.read_text().split('EXPECT:\n        DB ')
 row,tail=rest.split('\n',1)
 expected=bytearray(map(int,row.split(',')))
 expected[12:16]=(8388608-8192-pinned).to_bytes(4,'little')
 expected[20:24]=pinned.to_bytes(4,'little')
 f.write_text(head+'EXPECT:\n        DB '+','.join(map(str,expected))+'\n'+tail)
 print('pinned',pinned)""")
edit('8372608','8388608-8192-pinned')
spec=(P(os.environ['REPO'])/'specifications/MMS-Q10-INTERFACE.md').read_text().split(chr(96)*3+'asm\n')[1].split('        END')[0]
edit(' return p,q,r,z,extra',f""" Path('free.bin').write_bytes(asm('free',{spec!r},256)[0])
 high=asm('high',values(dict(PORT=port,APP=app,META=meta,**{{k:sym[k] for k in ['CREATE','SELECTX','GRANTX','REVOKE','OCCUPIED','BROKEN','HISTORY','BIND','SMALLIO','ERROR']}}))+origin(49152)+Path('../../mmsphaseb/client.mac').read_text(),49152)[0]
 assert len(high)<4096
 Path('phase.bin').write_bytes(asm('phase',origin(256)+'''        LD HL,IMAGE
        LD DE,0C000H
        LD BC,'''+str(len(high))+'''
        LDIR
        JP 0C000H
IMAGE:  DB 0''',256)[0][:-1]+high)
 return p,q,r,z,extra""")
p.write_text(s)
p=P('run.py')
s=p.read_text()
if rc: edit(' a[0x5f00:0x6200]=sw',''' if rc:
  for i in range(0x4e,0xad):
   if sw[i]==24 and (i+2+sw[i+1])%256==0x86:sw[i+1]-=2
  sw=sw.replace(bytes.fromhex('c386fd'),bytes.fromhex('c384fd'))
  sw[0x82:0x88]=bytes.fromhex('180008ed57f3')
  sw[0x11b:0x11f]=bytes.fromhex('78c8fbc9')
  a[0x5e8c:0x5e8f]=bytes.fromhex('c37afd')
  a[0x5e7a:0x5e8b]=bytes.fromhex('3e00e280fd3c328bfd783cc20ff4c300fd')
  a[0x5e00:0x5e1a]=bytes.fromhex('d979febe20387ad690fe6c3031131a1bfe0a2806e6fefe042024')
 a[0x5f00:0x6200]=sw''')
edit(" put(b'DETECT  COM',Path('detect.bin').read_bytes())"," put(b'DETECT  COM',Path('free.bin').read_bytes())\n put(b'PHASE   COM',Path('phase.bin').read_bytes())")
splice("  run('mmsmix')"," finally:",'''  def phase():
   run('phase','PHASE (PASS|FAIL)')
   assert b'PHASE FAIL' not in t.data
  phase()
  run('rsx load counter','RSX updated')
  run('rsx list','TICK 1[.]0')
  run('count','01 counter')
  phase()
  run('big','PASS 64512')
  run('rsx unload tick','RSX updated')
  run('count','Service unavailable')
  phase()
  run('big','PASS 64512')
  print('PASS ABI',tag,flush=True)
''')
p.write_text(s)
p=P('run.py')
s=p.read_text().replace('DISC unavailable','MMS unavailable').replace('DISC API 1.0','Free bytes 00[0-7][0-9A-F]{5}h').replace('600 if','30 if').replace("shutil.copyfile(w/'routes','routes')","if (w/'routes').exists():shutil.copyfile(w/'routes','routes')")
p.write_text(s)
if not rc:
 p=P('gen.py')
 s=p.read_text()
 edit('stub=bytes([0xf3,0x3e,meta,0xd3,port,0xe9])','stub=bytes([0xed,0x57,0x3e,meta,0xd3,port,0xe9,0x78,0xc9])')
 edit('LD DE,{gate}\n        LD BC,6','LD DE,{gate}\n        LD BC,9')
 edit('LD HL,0C99FH\n        LD (65525),HL','LD HL,0FB78H\n        LD (0FE8DH),HL\n        LD A,0C9H\n        LD (0FE8FH),A')
 p.write_text(s)
 p=P('dispatch.mac')
 s=p.read_text().replace('GATE+3','GATE+4').replace('65509','65526')
 edit('API:    LD A,(0FFE9H)','''API:    DI
        LD A,0
        JP PO,HASIFF
        INC A
HASIFF:''')
 edit('SEND:   LD SP,(SAVED)\n        LD HL,RETSTATUS','''SEND:   LD SP,(SAVED)
        LD HL,RETSTATUS
        JR Z,DIEXIT
        LD HL,0FE8DH
DIEXIT:''')
 p.write_text(s)
p=P('dispatch.mac')
s=p.read_text()
edit('HISTORY: DW 60427,65535','HISTORY: DW 0,0')
# Admission precedes stack borrowing. The mapped gateway already owns serialization.
edit('STFAIL:\n        XOR A','STFAIL: DI\n        XOR A\n        LD (OCCUPIED),A')
if rc:
 edit('PRESAVE:LD A,(0FD8BH)','''PRESAVE:LD A,(OCCUPIED)
        OR A
        JP NZ,DECLINE
        INC A
        LD (OCCUPIED),A
        LD A,(0FD8BH)''')
 s+='''
DECLINE:LD DE,(0FBFDH)
        LD HL,0FD53H
        LD (0FBFDH),HL
        POP AF
        EX AF,AF'
        LD A,(0FD8BH)
        LD B,A
        LD HL,DECLBACK
        LD A,(0F412H)
        SUB 2
        OUT (121),A
        LD SP,0FD53H
        JP 0FD5DH
DECLBACK:EX DE,HL
        LD SP,HL
        ; @app@
        LD A,B
        OR A
        LD B,8
        LD HL,RETSTATUS
        LD A,APP
        JP GATE+3
'''
 edit('GO:     JP LEND','''GO:     LD A,(ARMED)
        OR A
        JP NZ,LEND
        LD A,C
        CP 10
        JR Z,LATEIRQ
        AND 0FEH
        CP 4
        JP NZ,LEND
; Page FCh was deliberately excluded from speculative header inspection.
LATEIRQ:LD A,1
        LD (0FDC6H),A
        LD (ARMED),A
        LD A,I
        LD (OLDI),A
        LD A,0FDH
        LD I,A
        IM 2
        EI
        JP LEND''')
else:
 edit('HASIFF:\n        LD (IFFOLD),A','''HASIFF: EX AF,AF'
        LD A,(OCCUPIED)
        OR A
        JP NZ,DECLINE
        INC A
        LD (OCCUPIED),A
        EX AF,AF'
        LD (IFFOLD),A''')
 s+="""
DECLINE:EX AF,AF'
        OR A
        EXX
        LD SP,HL
        LD B,8
        JP SENDIFF
"""
 edit('SEND:   LD SP,(SAVED)','SEND:   LD SP,(SAVED)\nSENDIFF: NOP')
 edit('GO:     NOP','GO:     LD A,(DETAIL)\n        OR A\n        JP NZ,TAKEIRQ')
# Equal-length resize never needs a second object or new serial.
edit('        JR C,KEEPOLD\n        LD (LEFT),DE','''        JR C,KEEPOLD
        OR H
        OR L
        RET Z
        LD (LEFT),DE''')
s+='\nOCCUPIED: DB 0\n'
p.write_text(s)
# Distinguish a positive request rounding up to 65,536 units from zero.
edit('        LD L,H\n        LD H,A\n        LD A,H\n        OR L\n        JR Z,ERROR\n        LD A,9\n        LD (STATUS),A','''        LD L,H
        LD H,A
        LD A,9
        LD (STATUS),A
        LD A,H
        OR L
        JR Z,ERROR''')
p.write_text(s)
