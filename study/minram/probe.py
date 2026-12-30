"""Generate high-memory Z80 guests. No program is distributed on factory disks."""
from pathlib import Path
from banked_mms import SRC, ROOT
from check_banked_calls import assemble
import struct
lab=Path(__file__).parent
sdk=ROOT/'sdk/banked/mms'
dump=(SRC/'rc/sweep.mac').read_text().split('DUMP:')[1].split('STATUS:')[0]
def make(w,guest,put,active,maximum,rc,n):
 def build(name,s):
  b,l=assemble(w,'z80asm',name,'        ASEG\n        ORG 0C000H\n        LD SP,0F900H\n'+s+'\nDUMP:'+dump+'\n        END\n',0xc000)
  assert len(b)<0x3000,len(b)
  guest(name,b)
  return l
 body='';data='';out=0
 def op(code):
  nonlocal body
  body+='        '+code.replace('\n','\n        ').replace('        FALLBACK:', 'FALLBACK:').replace('        PROBED:', 'PROBED:')+'\n'
 def save(reg='A',size=1):
  nonlocal out
  op(f'LD (RESULT+{out}),{reg}');out+=size
 def request(name,sel,size,init=[],addr=None,handle=False):
  nonlocal data
  length=max(size,2,len(init)+2)
  data+=name+': DB '+','.join(map(str,[size,sel]+init+[0]*(length-2-len(init))))+'\n'
  if handle:op(f'LD HL,FULL+6\nLD DE,{name}+2\nLD BC,4\nLDIR')
  op('LD DE,'+(addr or name)+'\nCALL ROUTE')
  save()
 def snapshot(label,count):
  nonlocal out
  op(f'LD HL,{label}\nLD DE,RESULT+{out}\nLD BC,{count}\nLDIR');out+=count
 def finish(name,extra=''):
  nonlocal body,data,out
  op(f'LD DE,TEXTX\nLD C,9\nCALL 5\nLD HL,RESULT\nLD B,{out}\nCALL DUMP\nJP 0')
  assert out<256
  l=build(name,body+f"TEXTX: DB '{name}=$'\nRESULT: DS {out},0\n"+data+extra)
  body=data='';out=0
  return l
 def discovery():
  snapshot('5',3);snapshot('0FFF8H',4)
  for de in ['0','04D53H','01234H']:
   op('LD C,180\nLD DE,'+de+'\nLD HL,0\nCALL 5');save('HL',2);save('DE',2)
  op('CALL MMS_DISCOVER');save()
 api=(sdk/'mms.inc').read_text()+(sdk/'calls.inc').read_text()
 from zerotest import zero
 zero(build,lab)
 from extra import extra
 extra(build,maximum,active,api)
 discovery()
 op('OR A\nJR NZ,FALLBACK\nLD DE,NEED64\nCALL MMS_CALL\nJR PROBED\nFALLBACK: LD A,255\nPROBED: NOP')
 save()
 finish('detect',api+'\nNEED64: DB 10,0,0,0,1,0,0,0,0,0\n')
 def matrix(name,route):
  op('LD IX,1234H\nLD IY,5678H\nLD HL,0ABCDH\nLD (0F800H),HL')
  for i,size in enumerate([10,6,192,192,15,22,15,10,10,11,34,2,6,14,2,2]):
   init={0:[1],8:[1],9:[0,0,0,0,1],2:[0]*10+[0,1],3:[0]*10+[0,1],7:[0]*4+[1],13:[0]*8+[1]}.get(i,[])
   request('S'+str(i),i,size,init)
  request('BADLEN',10,33)
  request('ZERO',0,10)
  request('BADADR',0,2,addr='0FCFFH')
  request('NULLX',0,2,addr='0')
  request('OVERX',10,4,[0,248])
  request('ROWS',10,4,[0,160])
  save('IX',2);save('IY',2);save('SP',2);snapshot('0F800H',2)
  snapshot('S10',34);snapshot('S12',6)
  return finish(name,'ROUTE: '+route+'\n')
 matrix('raw','LD C,190\n        JP 5')
 if (lab/'empty.mac').exists():
  labels=matrix('stub','JP ZENTRY\n'+(lab/'empty.mac').read_text())
  print('prototype lengths',labels['ZENTRY']-labels['ZSTATUS'],labels['ZEND']-labels['ZENTRY'],flush=True)
 if not active:return
 request('OVER',0,10,list(struct.pack('<I',maximum+1)))
 request('FULL',0,10,list(struct.pack('<I',maximum)))
 request('INFOA',10,34);request('MAXA',12,6);request('TRYA',0,10,[1])
 request('FREEX',1,6,handle=True);request('STALE',1,6,handle=True)
 request('AGAIN',0,10,list(struct.pack('<I',maximum)));request('ALLX',11,2)
 request('INFOB',10,34);request('MAXB',12,6)
 for b in ['INFOA','INFOB','MAXA','MAXB']:snapshot(b,34 if b.startswith('INFO') else 6)
 finish('exhaust','ROUTE: LD C,190\n        JP 5\n')
 if maximum>=65536:
  s=(SRC/'rc/sweep.mac').read_text()
  s=s[:s.index('        LD DE,MAX')]+'        LD HL,0\n        LD (MAX+2),HL\n        INC HL\n        LD (MAX+4),HL\n'+s[s.index('        LD DE,MAX\n        LD HL,0000AH'):]
  guest('sixty',assemble(w,'z80asm','sixty',s,0xc000)[0])
 limit=(16000 if n==1 else 16384) if rc else {1:23168,2:32384}.get(n,32768)
 print('map test',limit,flush=True)
 defines=f'LOWX EQU {maximum&65535}\nHIGHX EQU {maximum>>16}\nUNITS EQU {maximum//128}\nCEILING EQU {limit}\n'
 guest('boundary',assemble(w,'z80asm','boundary',defines+(lab/'maptest.mac').read_text(),0xc000)[0])
