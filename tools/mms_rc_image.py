"""Disposable RCZ80_std Phase D boot image. Never use on installed media."""
from pathlib import Path
import struct
from check_banked_calls import assemble

def patch(w,root,a,m,early):
 rc=True
 from binascii import crc_hqx
 o=1024 if rc else 0
 crc=lambda i,j:struct.pack('<H',crc_hqx(a[o+i:o+j],65535))
 rec=lambda:crc(0x11380,0x11d00)
 core=lambda:crc(0x8080,0xed80)
 assert a[o+0x11711:o+0x11713]==core()
 assert a[o+0x1428:o+0x142a]==rec()==a[o+0x8028:o+0x802a]
 x=o+0x7f80
 b=x+0x5600
 assert m[451:][:24]==bytes.fromhex('feb4200f21adb2197cb52007214d4d110001c90e26c30060')
 assert len(m)==492
 assert a[b+0x39:b+0x40]==bytes.fromhex('3eff6f260044c9')
 assert m[-7:]==a[b+0x39:b+0x40]
 hook=o+0x11380+0x147
 assert a[hook:hook+6]==bytes.fromhex('21002e11007e')
 a[hook:hook+3]=bytes.fromhex('cd0056')
 def batch(addr):
  params=dict(BASE=addr,GET=0x40ab if rc else 0x408b,WINDOW=0xfc22 if rc else 0xff4f,WARM=0xfbe8 if rc else 0xff3c,UB_ENTRY=0x6000,UB_DMA=0x6cf0)
  src=''.join(f'{k} EQU {v}\n' for k,v in params.items())+(root/'src/banked/batchinput.mac').read_text()
  src=src.replace("DB 2,","DB 1,")
  return assemble(w,'z80asm','xs'+str(addr),src,addr)
 old,_=batch(0x5600)
 new,labels=batch(0xc00)
 assert len(old)==len(new)==510 and a[b:b+510]==old
 assert not any(a[x+0xc00:x+0xe00])
 a[x+0xc00:x+0xdfe]=new
 for i,prev,label in [(0x2e1+rc,'ca4e56','XS_ZERO'),(0x2e6+rc,'ca0056','XS_MANAGER'),(0x4dd2-2*rc,'cd5e56','XS_LINE')]:
  assert a[x+i:x+i+3]==bytes.fromhex(prev)
  a[x+i+1:x+i+3]=struct.pack('<H',labels[label])
 print("XSUB",len(new),hex(labels["XS_MANAGER"]),hex(labels["XS_ZERO"]),hex(labels["XS_LINE"]),flush=True)
 assert a[x+0x4028:x+0x402b]==bytes.fromhex('c35bfb')
 assert a[x+0x13e8:x+0x1400]==bytes.fromhex('0e26c30060')+bytes(19)
 assert a[x+0x4017:x+0x402b]==bytes.fromhex('3122fcf5dd2a1a41fd2a1c41af32f8fb3cc35bfb')
 pre=bytes.fromhex('3e31d378c3361e')
 assert len(m)+len(pre)+7<=512
 a[b:b+512]=(m+pre).ljust(512,b'Z')
 print('with pre-save and scratch',len(m)+len(pre)+7,flush=True)
 if rc:
  assert a[0x61f6:0x6200]==bytes.fromhex('57a800000000f6fff6ff')
  a[0x61f8:0x61fc]=b'BCPB'
  assert a[0x5a33:0x5a36]==bytes.fromhex('cadcfb')
  assert a[0x5c03:0x5c40]==bytes([255])*61
  a[0x5a34:0x5a36]=bytes.fromhex('03f6')
  a[0x5c03:0x5c1b]=bytes.fromhex('3a12f4d37a21424322f8bf21504222fabf3e3ed37ac3dcfb')
  print('RC cold refresh 24 bytes',flush=True)
 else:
  assert a[0x8095:0x80a0]==bytes.fromhex('2100281100fd01cf02edb0')
  assert not any(a[0xaa4f:0xaa80])
  a[0xaa78:0xaa7c]=b'BCPB'
  a[0x809c]=0xfc
 early()
 a[o+0x11711:o+0x11713]=core()
 for i in (0x1428,0x8028):a[o+i:o+i+2]=rec()
 # RC application page only. All offsets relative to FD00h.
 sw=bytearray(a[0x5f00:0x6200])
 def putat(i,data):
  assert 0<=i<=768-len(data)
  sw[i:i+len(data)]=data
 assert sw[:3]==bytes.fromhex('c39afd') and sw[120:126]==bytes.fromhex('d90686c386fd')
 assert a[0x8380+0x4260:0x8380+0x4266]==bytes.fromhex('d602fe0f3052')
 assert a[0x8380+0x42b8:0x8380+0x42be]==bytes.fromhex('2100003effc9')
 for selector in range(2,25):
  n=min(selector,17)
  start=0xa9+4*(n-2) if n<8 else 0xd9+4*(n-8) if n<17 else 0x112
  pos=3*(selector+1)
  assert sw[pos]==195
  old=int.from_bytes(sw[pos+1:pos+3],'little')-0xfd00
  assert a[0x5f00+old:0x5f03+old]==bytes([217,6,selector])
  putat(pos+1,(0xfd00+start).to_bytes(2,'little'))
  disp=0x116-start-4
  assert -128<=disp<=127
  putat(start,bytes([62,n,24,disp&255]))
 putat(0x116,bytes.fromhex('d947c386fd'))
 putat(0x78,bytes.fromhex('c3fdfd'))
 putat(0xfd,bytes.fromhex('d9c37bfd'))
 putat(0x7b,bytes.fromhex('06861807'))
 putat(0x101,bytes(17))
 isr=bytes.fromhex('f5e52101fedb81777dfe1128043c32c6fde1f1fbed4d')
 assert len(isr)==22
 putat(0xc3,isr)
 new=bytes.fromhex('78feffc20ff4d979febe20327afea2202d131a1be6fefe042024ed73fbfb3122fced57326afd3a12f4d37a3e0132c6bd3277fd3e3ed37a3efded47ed5efbd9c30ff43a77fdb72004ed73fbfbc34af4083a77fdb72004ed7bfdfbc3aaf43a77fd3d200e3277fdf3ed563e00ed47ed7bfdfb3a12f4c390fd001bf6f5e53a12f4d37a2ac6bd26bedb81777dfe1128043c32c6bd3e3ed37ae1f1fbed4d')
 assert a[0x5e00:0x5e8c]==b'\xff'*140 and a[0x5c1b:0x5c40]==b'\xff'*37
 a[0x5c1b:0x5c1b+len(new)-122]=new[122:]
 assert a[0x5e8c:0x5e8f]==bytes.fromhex('c30ff4')
 for i,old,dest in [(0x5a46,'ed73fbfb',0xfd42),(0x5aa5,'ed7bfdfb',0xfd4f),(0x5b6d,'3a12f4',0xfd5d)]:
  assert a[i:i+len(bytes.fromhex(old))]==bytes.fromhex(old)
  a[i:i+3]=struct.pack('<BH',195,dest)
 a[0x5e00:0x5e7a]=new[:122]
 assert len(sw)==768
 if rc:
  for i in range(0x4e,0xad):
   if sw[i]==24 and (i+2+sw[i+1])%256==0x86:sw[i+1]-=2
  sw=sw.replace(bytes.fromhex('c386fd'),bytes.fromhex('c384fd'))
  sw[0x82:0x88]=bytes.fromhex('180008ed57f3')
  sw[0x11b:0x11f]=bytes.fromhex('78c8fbc9')
  a[0x5e8c:0x5e8f]=bytes.fromhex('c37afd')
  a[0x5e7a:0x5e8b]=bytes.fromhex('3e00e280fd3c328bfd783cc20ff4c300fd')
  a[0x5e00:0x5e1a]=bytes.fromhex('d979febe20381812')+bytes(18)
 # Reproduce build_banked.py BMJUMPS for this private disk's STAT.COM.
 # Keep the full 78-byte compatibility check, including changed jump targets.
 directory=0x20400
 row=next(i for i in range(directory,directory+0x4000,32) if a[i:i+12]==b'\0STAT    COM')
 blocks=struct.unpack_from('<8H',a,row+16)
 original=a[0x5f00:0x5f00+78]
 hits=[]
 for block in filter(None,blocks):
  base=directory+4096*block
  pos=a.find(original,base,base+4096)
  if pos>=0:hits.append(pos)
 assert hits==[0x116376]
 a[hits[0]:hits[0]+78]=sw[:78]
 a[0x5f00:0x6200]=sw

def build(w,root,a,put,asm,mode,early):
 import re
 src=root/'src/banked/mms/rc'
 def link(name,addr,**values):
  text=(src/(name+'.mac')).read_text().replace('; CLAIM-SOURCE',(src/'claim.inc').read_text())
  # Force a firmware restart at a specific transition in the test installer.
  if name=='install' and mode in ('mmsearly','mmsmarked','mmsloaded'):
   cut={'mmsearly':'        CALL MARK','mmsmarked':'        LD HL,IMAGE','mmsloaded':'        LD HL,PUBLISH'}[mode]
   assert text.count(cut)==1
   text=text.replace(cut,'        LD BC,0F001H\n        JP FW\n'+cut)
  if name=='install' and mode=='mmsreplay':
   cut='        CALL MARK'
   assert text.count(cut)==1
   text=text.replace(cut,'''        LD HL,04380H
        LD IX,MARKER
        LD B,16
        CALL CHECKMARK
        JR NZ,NEWTEST
        LD BC,0F001H
        JP FW
NEWTEST:
'''+cut)
  if name=='recover' and mode in ('mmsretired','mmsopen'):
   cut='        LD E,8\n        CALL CHANGE' if mode=='mmsretired' else 'CHECKD: CALL READ'
   assert text.count(cut)==1
   text=text.replace(cut,'        LD BC,0F001H\n        JP FW\n'+cut)
  text=''.join(f'{k} EQU {v}\n' for k,v in values.items())+text
  data,sym=assemble(w,'z80asm',name,text,addr)
  for val,label in re.findall(r'^([a-f0-9]{4}) .{27}(\w+):',(w/(name+'.lst')).read_text(),re.M):
   sym[label]=int(val,16)
  return data,sym
 patch(w,root,a,link('mms',0x5600)[0],early)
 code,g=link('overlay',0xfe31)
 raw,r=link('resident',924)
 irq=raw[0x1e07-924:r['IRQLIMIT']-924]
 tail=raw[8192-924:-1]
 body=raw[:100]+bytes(163)+raw[263:r['TEMPLATE']-924]+code
 print('overlay',len(code),'body',len(body),'irq',len(irq),'tail',len(tail),flush=True)
 assert (len(tail)+127)//128==11, "Recompute the independent reservation guard and sweep oracle"
 assert len(code)==94 and len(irq)==109 and len(body)<=4708
 assert raw[r['SMALLIO']-924+9:r['SMALLIO']-924+12]==struct.pack('<BH',205,r['RREC'])
 assert r['PRESAVE']==0x1e36 and r['DISPATCH']==1187 and r['MASKS']%256<=248
 load,l=link('load',49152,METACT=r['METACT']+1,FREEU=r['FREEU'],EMPTYCT=r['EMPTYCT']+1,TAILSIZE=len(tail),BODYLEN=len(body))
 image=load[:l['IRQT']-49152]+irq+body+tail
 installer,b=link('install',256,IMGSIZE=len(image),RETIRE=r['RETIRE'])
 assert b['PUBEND']-b['WSTUB']<=40 and a[0x9680:0x9683]==bytes.fromhex('c3cc01')
 put(b'MRECOVERCOM',link('recover',256)[0])
 put(b'MMSINIT COM',installer[:b['IMAGE']-256]+image)
 if mode=='mmsclean':
  return 253952-256-(57+(len(tail)+127)//128)*128
 data=link('sweep',0xc000)[0]
 put(b'SWEEP   COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
 put(b'RESTART COM',link('restart',256)[0])
 from mms_fdf_probe import pressure
 pressure(root,w,put,r,rc=True)
 for n in ('blocks','limits','abandon','leak','high','lifetime'):
  values={k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()}
  data=asm(n,0xc000,**(values|dict(PORT=120,APP=52,META=49) if n in ('high','lifetime') else {}))[0]
  put(n.upper().ljust(8).encode()+b'COM',bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data)
 return 253952-256-(57+(len(tail)+127)//128)*128
