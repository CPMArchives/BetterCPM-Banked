"""Adapt isolated state and clients after mmssig generation, before assembly."""
from pathlib import Path as P
import sys
rc=sys.argv[1]=='rc'
block=sys.argv[2]=='B'
gate,sp,finish,discover=(0xfd8c,0xfbfd,0xfd94,0x57c3) if rc else (0xffef,0xff0b,0xfff5,0x57d7)
def edit(file,old,new):
 p=P(file)
 s=p.read_text()
 assert old in s,old
 p.write_text(s.replace(old,new,1))
# Return from ordinary BDOS via a stack-inserted switch stub. This test
# requires writable shared stack space below C000h on both platforms.
pub=f"""PUBLISH:LD A,{{system}}
        OUT ({{port}}),A
        LD HL,0C000H+PATCH-PUBLISH
        LD DE,013E8H
        LD BC,PLIMIT-PATCH
        LDIR
        LD A,{{app}}
        OUT ({{port}}),A
        RET
PATCH:  CP 190
        JP NZ,{discover}
        LD HL,({sp})
        DEC HL
        LD (HL),{gate>>8}
        DEC HL
        LD (HL),{gate&255}
        LD ({sp}),HL
        LD HL,{{sym['API']}}
        RET
PLIMIT:
PUBEND:"""
s=P('gen.py').read_text()
i=s.index('  publisher=f')
j=s.index(" if name=='install'",i)
s=s[:i]+'  publisher=f"""'+pub+'"""'+s[j:]
P('gen.py').write_text(s)
edit('gen.py','STUB:   DB','STUB:   DB')
edit('gen.py','        LD BC,6\n        LDIR\n        LD A,{app}',f'''        LD BC,6
        LDIR
        LD HL,0C99FH
        LD ({finish}),HL
        LD A,{{app}}''')
# Start the dispatcher in the storage bank. Keep the private BOOT route.
selector="""        LD A,(DE)
        INC DE
""" if block else "        LD A,B\n"
api=f"""API:    LD (SIX+2),IX
        LD (SIY+2),IY
        LD A,1
        LD (PUB),A
        LD A,C
        CP 190
        JR NZ,REFUSED
{selector}        CP 14
        JR Z,RELEASEX
        JR NC,REFUSED
        LD C,A
        LD A,(ACTIVE)
        OR A
        JR NZ,REFUSED
        LD A,D
        CP 0AAH
        JR NZ,REFUSED
        LD A,E
        OR A
        JR NZ,REFUSED
        LD A,C
        CP 12
        JR C,GO
        INC C
        CP 13
        JR NZ,GO
        INC C
GO:     JP DISPATCH
RELEASEX:
        LD A,(ACTIVE)
        OR A
        JR Z,REFUSED
        LD BC,0EBEH
        JP DISPATCH
REFUSED:SCF
        JP ENDCALL
PUB:    DB 0
REGS:   PUSH AF
        XOR A
        LD (PUB),A
SIX:    LD IX,0
SIY:    LD IY,0
        POP AF
        RET
PUBLICEND:
        PUSH HL
        CALL REGS
        LD HL,{finish}
        LD A,APP
        JP GATE+3
"""
f='dispatch.mac'
edit(f,'TEMPLATE:',api+'TEMPLATE:')
edit(f,'        LD B,A\n        POP HL\n        LD A,APP','''        LD B,A
        POP HL
        PUSH AF
        LD A,(PUB)
        OR A
        JR Z,PRIVATE
        POP AF
        JP PUBLICEND
PRIVATE:POP AF
        LD A,APP''')
edit(f,'        LD HL,DISPATCH\n        JP GATE','        LD HL,API\n        JP GATE')
edit(f,'        LD A,(0AA00H)\n        LD HL,OWNER','        LD A,(SESSIONX)\n        LD HL,OWNER')
edit(f,'APPLY:  ; @app@',f'''APPLY:  CALL REGS
        LD HL,{finish}
        PUSH HL
        ; @app@''')
# Only the public workload maps. Private boot never calls APPLY.
edit('gen.py'," print('history'", " print('ABI addresses',hex(sym['API']),hex(sym['TEMPLATE']),flush=True)\n print('history'")
# Keep the original workload assertions, translate A to carry at the client.
setup="""        LD A,C
        LD (0A9FFH),A
        LD B,0A5H
        LD DE,0A9FFH
""" if block else """        LD B,C
        LD DE,0AA00H
"""
call="""        LD IX,01234H
        LD IY,05678H
        LD A,C
        ADD A,10
        OUT (115),A
"""+setup+"""        LD C,190
        CALL 5
        PUSH AF
        LD A,50
        OUT (115),A
        PUSH IX
        POP HL
        LD DE,01234H
        OR A
        SBC HL,DE
        JP NZ,BAD
        PUSH IY
        POP HL
        LD DE,05678H
        OR A
        SBC HL,DE
        JP NZ,BAD
        POP AF
        OR A
        RET Z
        SCF
        RET
"""
edit('gen.py',"  body,sy=asm(name",'''  if name=='mix':
   text=text[:text.index('COMMON:')]+'COMMON: '+'''+repr(call)+'''+ 'IMAGE: DB 0'
   text=text.replace('PREDICT: LD C,13','PREDICT: LD C,12').replace('MAP: LD C,15','MAP: LD C,13')
  body,sy=asm(name''')
p=P('mixsrc.mac')
s=p.read_text().split('DONEZ:')[0]+'''DONEZ:  LD A,90
        LD (FAILED+8),A
        LD C,255
        CALL COMMON
        JP NC,BAD
        LD A,05AH
        LD (0A9FFH),A
'''
p.write_text(s)
# High code uses CALL 5 only before MAP. Release goes through FD00h.
p=P('hi.mac')
s=p.read_text()
s=s[:s.index('        LD C,15\n        CALL ENTERH\n        JR NC,HALTED')]+'''        CALL RELEASE
        RET
HALTED: CALL DIRECT
        SCF
        RET
'''+s[s.index('LIMITS:'):]
s=s.replace('        LD HL,DISPATCH\n        LD DE,0AA00H\n        JP GATE','''        LD C,13
        LD A,23
        OUT (115),A
'''+setup+'''        LD C,190
        CALL 5
        PUSH AF
        LD A,50
        OUT (115),A
        POP AF
        OR A
        RET Z
        SCF
        RET''')
s=s[:s.index('DIRECT:')]+'''DIRECT: LD C,14
        LD A,24
        OUT (115),A
'''+(setup if block else '        LD B,14\n        LD DE,0FFFFH\n')+'''        LD C,190
        CALL 0FD00H
        PUSH AF
        LD A,50
        OUT (115),A
        POP AF
        OR A
        RET Z
        SCF
        RET
'''+s[s.index('RELEASE:'):]
p.write_text(s)
p=P('run.py')
s=p.read_text().replace(" print('pages'", """ put(b'COUNTER RSX',Path('counter.rsx').read_bytes())
 put(b'COUNT   COM',Path('count.bin').read_bytes())
 print('pages'""")
s=s[:s.index("  def survey():")]+"""  run('detect','DISC unavailable')
  run('admtst','MMS PASS')
  run('detect','DISC API 1.0')
  run('mmsmix')
  assert b'MMS PASS' in t.data[t.data.rfind(b'mmsmix'):] or t.data.count(b'MMS PASS')>=2
  run('rsx load counter','RSX updated')
  run('rsx list','TICK 1[.]0')
  run('count','01 counter')
  run('mmsmix')
  assert t.data.count(b'MMS PASS')>=3
  run('count','02 counter')
  run('big','PASS 64512')
  run('rsx unload tick','RSX updated')
  run('count','Service unavailable')
  run('mmsmix')
  assert t.data.count(b'MMS PASS')>=4
  run('big','PASS 64512')
  print('PASS ABI',tag,flush=True)
"""+s[s.rindex(' finally:'):]
p.write_text(s)
if rc:edit('gen.py','1024+len(data)<=5120','1024+len(data)<=5632')
edit('hi.mac','        LD BC,1024\nVERIFY:', '        LD BC,78\nVERIFY:')
edit('hi.mac','LD A,23\n','LD A,223\n')
edit('hi.mac','LD A,24\n','LD A,224\n')
edit('gen.py','ADD A,10\\n','ADD A,210\\n')
edit('gen.py','LD A,50\\n','LD A,250\\n')
edit('hi.mac','LD A,50\n','LD A,250\n')
edit('hi.mac','LD A,50\n','LD A,250\n')
# Use a spare operation field in the existing block. Keep READ/WRITE at 192.
if block:
 edit('dispatch.mac','        LD A,(DE)\n        INC DE\n        CP 14','        LD HL,47\n        ADD HL,DE\n        LD A,(HL)\n        CP 14')
 for file in ('gen.py','hi.mac'):
  p=P(file)
  p.write_text(p.read_text().replace('0A9FFH),A','0AA2FH),A').replace('LD DE,0A9FFH','LD DE,0AA00H').replace('LD B,0A5H'+('\\n' if file=='gen.py' else '\n')+'        LD DE,0AA00H','LD DE,0AA00H'))
from check_banked_calls import assemble
from tempfile import TemporaryDirectory
src=(P(__file__).parent/'wrapper.mac').read_text()
src=src.replace('@SELECT','LD (0AA2FH),A' if block else 'LD B,A').replace('@DROP','NZ' if block else 'Z').replace('@SUB','Z' if block else 'NZ').replace('@TEXT','B unaffected' if block else 'C diverted')
with TemporaryDirectory() as tmp:
 P('wrap.bin').write_bytes(assemble(P(tmp),'z80asm','wrap',src,256)[0])
edit('run.py'," put(b'COUNT   COM'", " put(b'WRAP    COM',Path('wrap.bin').read_bytes())\n put(b'COUNT   COM'")
edit('run.py',"  run('count','01 counter')","  run('count','01 counter')\n  run('wrap','WRAP "+('B unaffected' if block else 'C diverted')+"')")
# Compare all 1024 bytes and report changed offsets, including BDOS scratch.
p=P('hi.mac')
s=p.read_text().replace('LD BC,78\nVERIFY:', 'LD BC,1024\nVERIFY:').replace('CP (HL)\n        JR NZ,NOOS\n        INC DE','''CP (HL)
        JR Z,SAMEBYTE
        LD A,251
        OUT (115),A
        LD A,H
        AND 15
        ADD A,225
        OUT (115),A
        LD A,L
        RRCA
        RRCA
        RRCA
        RRCA
        AND 15
        ADD A,225
        OUT (115),A
        LD A,L
        AND 15
        ADD A,225
        OUT (115),A
SAMEBYTE:INC DE''')
s=s.replace('        CALL 5\n','        CALL 5\n').replace('        LD A,223','        CALL SENTINELS\n        LD A,223').replace('        LD A,224','        CALL SENTINELS\n        LD A,224')
s=s.replace('        OUT (115),A\n        POP AF\n        OR A','''        OUT (115),A
        PUSH IX
        POP HL
        PUSH DE
        LD DE,01234H
        OR A
        SBC HL,DE
        JP NZ,FAILHI
        PUSH IY
        POP HL
        LD DE,05678H
        OR A
        SBC HL,DE
        JP NZ,FAILHI
        POP DE
        POP AF
        OR A''')
p.write_text(s+'''
SENTINELS:
        LD IX,01234H
        LD IY,05678H
        RET
FAILHI: LD A,252
        OUT (115),A
        HALT
''')
# Optional extra pass with a private forwarder in the test client. Resolve TICK
# once. Call it sequentially before each ordinary call, never inside BDOS.
edit('gen.py',"  body,sy=asm(name",'''  if name=='mix':
   text=text.replace('        LD A,C\\n        ADD A,210','        LD (0B810H),SP\\n        LD A,C\\n        ADD A,210')
   text=text.replace('        PUSH IX','        LD HL,(0B810H)\\n        INC HL\\n        INC HL\\n        OR A\\n        SBC HL,SP\\n        LD A,H\\n        OR L\\n        JP NZ,BAD\\n        PUSH IX')
   text=text.replace('LD HL,(0B810H)\\n        INC HL\\n        INC HL','LD HL,(0B810H)\\n        DEC HL\\n        DEC HL')
   if __import__('os').getenv('WRAPPED'):
    text=text.replace('        LD A,201',"""        LD C,182
        LD DE,LOOKUP
        CALL 5
        OR A
        JP NZ,BAD
        LD (TICK+1),HL
        LD HL,PROXY
        LD DE,0B700H
        LD BC,PROXYEND-PROXY
        LDIR
        LD HL,0B700H
        LD (6),HL
        LD A,201""")
    text=text.replace('EXIT:   LD A,202',"""EXIT:   LD HL,0FD00H
        LD (6),HL
        LD A,202""")
    text=text.replace('IMAGE: DB 0',"""LOOKUP: DB 1,20,0,0,'TICK',1,0
        DS 10,0
PROXY:  PUSH BC
        PUSH DE
        PUSH HL
        PUSH IX
        PUSH IY
        LD E,1
TICK:   CALL 0
        OR A
        JP NZ,BAD
        POP IY
        POP IX
        POP HL
        POP DE
        POP BC
        JP 0FD00H
PROXYEND:
IMAGE: DB 0""")
  body,sy=asm(name''')
edit('gen.py',"   high,_=asm('high'", """   orig=Path('hi.mac').read_text()
   if __import__('os').getenv('WRAPPED'):
    Path('hi.mac').write_text(orig.replace('LD HL,(6)\\n        LD DE,0FD00H','LD HL,(6)\\n        LD DE,0B700H'))
   high,_=asm('high'""")
edit('gen.py','   print("high bytes"',"""   Path('hi.mac').write_text(orig)
   print("high bytes\"""")
edit('gen.py'," print('mix',len(z)", """ __import__('os').environ['WRAPPED']='1'
 Path('chain.bin').write_bytes(client('mix',guest('mixsrc')))
 del __import__('os').environ['WRAPPED']
 print('mix',len(z)""")
edit('run.py'," put(b'WRAP", " put(b'CHAIN   COM',Path('chain.bin').read_bytes())\n put(b'WRAP")
edit('run.py',"  run('count','02 counter')","""  run('count','02 counter')
  run('chain','MMS PASS')
  run('count','31 counter')""")
edit('run.py',"  assert t.data.count(b'MMS PASS')>=4","  assert t.data.count(b'MMS PASS')==5")
# Check rejected high calls while the low page remains displaced.
select='LD (0AA2FH),A' if block else 'LD B,A'
edit('hi.mac','        LD (0CC00H),SP',f'''        LD (0CC00H),SP
        LD A,10
        {select}
        LD C,190
        CALL DENIED
        LD A,14
        {select}
        LD C,189
        CALL DENIED
        LD A,253
        OUT (115),A''')
with P('hi.mac').open('a') as stream:
 stream.write("""
DENIED: LD DE,0AA00H
        CALL SENTINELS
        CALL 0FD00H
        OR A
        JP Z,FAILHI
        LD HL,(0FD01H)
        LD DE,OVERLAY+6
        OR A
        SBC HL,DE
        JP NZ,FAILHI
        RET
""")
p=P('hi.mac')
p.write_text(p.read_text().replace('JR NZ,NOOS','JP NZ,NOOS'))
