from pathlib import Path
from check_banked_calls import assemble
import re

def build_clients(w,rc,tag):
 def asm(name,text,origin):
  data,sym=assemble(w,'z80asm',name,text+'\n        END\n',origin)
  listing=(w/(name+'.lst')).read_text()
  Path(tag+'.'+name+'.lst').write_text(listing)
  for addr,label in re.findall(r'^([a-f0-9]{4}) .{27}(\w+):',listing,re.M):
   sym[label]=int(addr,16)
  return data,sym
 def values(d):
  return ''.join(f'{k} EQU {v}\n' for k,v in d.items())
 gate=0xfd8c if rc else 0xffef
 window=0xfe31 if rc else 0xff4f
 overlay=window if rc else window+22
 system,meta,app,port=(50,60,52,120) if rc else (0,3,1,21)
 constants=dict(META=meta,PORT=port,SYSTEM=system,APP=app,WINDOW=window,GATE=gate,OVERLAY=overlay)
 def origin(n):return '        ASEG\n        ORG '+str(n)+'\n'
 code,g=asm('overlay',values(constants)+origin(overlay)+Path('gate.mac').read_text()+Path('rc.mac' if rc else 'cp.mac').read_text(),overlay)
 assert len(code)+overlay<=window+128
 library=Path('services.mac').read_text()
 for i,label in enumerate(['KA','KF','KR','KW','KI'],1):
  library=library.replace(f'056{i*3:02X}H',label)
  constants[label]=g[label]
 assert '0560' not in library
 constants['GLEN']=len(code)
 dispatch=Path('dispatch.mac').read_text().replace('; @system@','LD A,51\n        OUT (121),A' if rc else '').replace('; @app@','LD A,53\n        OUT (121),A' if rc else '')
 data,sym=asm('resident',values(constants)+origin(0x800)+library+dispatch+'        DB 0',0x800)
 assert sym['DISPATCH']==0x800+1445
 data=data[:sym['DATA0']-2048]+bytes(551)+data[1445:-1]+code
 assert 2048+len(data)<=4096
 stub=bytes([0xf3,0x3e,meta,0xd3,port,0xe9])
 # Only installation needs a temporary common copy and bank selection.
 install,_=asm('load',origin(0xa100)+f'''        LD A,{meta}
        OUT ({port}),A
        LD HL,RES
        LD DE,0800H
        LD BC,{len(data)}
        LDIR
        LD HL,STUB
        LD DE,{gate}
        LD BC,6
        LDIR
        LD A,{app}
        OUT ({port}),A
        RET
STUB:   DB {','.join(map(str,stub))}
RES:    DB 0''',0xa100)
 install=install[:-1]+data
 labels='OWNER NEWHO SIZE OBJECT DEST TOFF OFFSET LENGTH BUF VALUE AVAIL'.split()
 packet=0xaa00
 ops='ALLOC FREE READ WRITE FILL COPY QUERY RESIZE RESERVE TRANSFER INFO FREEALL'.split()
 def client(name,src,blob=b''):
  text=values({k:packet+sym[k]-sym['OWNER'] for k in labels})+origin(0x100)+'''        DI
        LD SP,0B000H
        LD A,201
        OUT (115),A
'''
  if blob:text+=f'''        LD HL,IMAGE
        LD DE,0A100H
        LD BC,{len(blob)}
        LDIR
        CALL 0A100H
'''
  text+=f'''        LD HL,09000H
        LD DE,09001H
        LD BC,019FFH
        LD (HL),05AH
        LDIR
        LD HL,{window}
        LD DE,0AB00H
        LD BC,128
        LDIR
'''+src+f'''
        LD HL,09000H
GUARD:  LD A,(HL)
        CP 05AH
        JP NZ,BAD
        INC HL
        LD A,H
        CP 0AAH
        JR NZ,GUARD
        LD HL,{window}
        LD DE,0AB00H
        LD B,128
SAME:   LD A,(DE)
        CP (HL)
        JR NZ,BAD
        INC HL
        INC DE
        DJNZ SAME
        LD DE,OK
        JR EXIT
BAD:    LD DE,FAILED
EXIT:   LD A,202
        OUT (115),A
        LD C,9
        CALL 5
        JP 0
OK:     DB 'MMS PASS$'
FAILED: DB 'MMS FAIL?$'
'''
  for i,op in enumerate(ops):
   if 'CALL '+op+'\n' in src:text+=f'{op}: LD C,{i}\n        JR COMMON\n'
  text+=f'''COMMON: LD B,A
        LD DE,{packet}
        LD HL,{sym['DISPATCH']}
        CALL {gate}
        LD A,B
        RET
IMAGE:  DB 0'''
  body,sy=asm(name,text,0x100)
  return body[:-1]+blob
 p=client('install',Path('suite.mac').read_text()+Path('hold.mac').read_text(),install)
 q=client('verify',Path('checkclient.mac').read_text())
 print('bank',len(data),'overlay',len(code),'install',len(p),'client',len(q),flush=True)
 return p,q,client("pagesprobe",Path("pages.mac").read_text())
