from pathlib import Path
from check_banked_calls import assemble
import struct,re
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
 common=values(dict(META=60 if rc else 3,PORT=120 if rc else 21,SYSTEM=50 if rc else 0))+'''        ASEG
        ORG 09000H
        JP ENTRY
'''+Path('bridge.mac').read_text()
 _,g=asm('gate',common+'ENTRY: RET',0x9000)
 library=Path('services.mac').read_text()
 for i,label in enumerate(['KA','KF','KR','KW','KI'],1):
  library=library.replace(f'056{i*3:02X}H',label)
 assert '0560' not in library
 data,sym=asm('resident',values({k:g[k] for k in ('KA','KF','KR','KW','KI')})+'''        ASEG
        ORG 0800H
'''+library+'        DB 0',0x800)
 assert sym['LAST']==0x800+1445 and len(data)==1446
 data=data[:sym["DATA0"]-0x800].ljust(1445,b"\0")
 labels='ALLOC FREE READ WRITE FILL COPY QUERY RESIZE RESERVE TRANSFER INFO FREEALL OWNER NEWHO SIZE OBJECT DEST TOFF OFFSET LENGTH BUF VALUE AVAIL TABLE'.split()
 entry=values({k:sym[k] for k in labels})+common+'''ENTRY:  DI
        LD SP,0B000H
        LD A,201
        OUT (115),A
'''+('        LD A,51\n        OUT (121),A\n' if rc else '')+'''        CALL RETURN
'''
 leave='''        LD DE,OK
        JR EXIT
BAD:    LD DE,FAILED
EXIT:   LD A,202
        OUT (115),A
'''+('        LD A,52\n        OUT (120),A\n        LD A,53\n        OUT (121),A\n' if rc else '        LD A,1\n        OUT (21),A\n')+'''        LD C,9
        CALL 5
        JP 0
OK:     DB 'MMS PASS$'
FAILED: DB 'MMS FAIL?$'
'''
 def client(name,src,blob=b''):
  body,sy=asm(name,entry+src+leave+'IMAGE: DB 0',0x9000)
  assert sy['IMAGE']==0x9000+len(body)-1
  body=body[:-1]+blob
  assert len(body)<0x1800
  return bytes.fromhex('f3210f0111009001')+struct.pack('<H',len(body))+bytes.fromhex('edb0c30090')+body
 installer=client('install','''        LD HL,IMAGE
        LD DE,0800H
        LD BC,1445
        LDIR
'''+Path('suite.mac').read_text()+Path('hold.mac').read_text(),data)
 check=client('verify',Path('checkclient.mac').read_text())
 print('resident',len(data),'gateway',g['BRDONE']-g['KA'],'install',len(installer),'client',len(check),flush=True)
 return installer,check
