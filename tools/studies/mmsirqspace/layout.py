"""Assemble the study's RC63 page-63 reservations directly from profile sources."""
from pathlib import Path as P
import tempfile,subprocess,os
assert __debug__
root=P(__file__).resolve().parent
src=root.parents[2]/'profiles/tpa63/rc2014/src/banked/romwbw'
def asm(code):
 with tempfile.TemporaryDirectory() as w:
  p=P(w)
  (p/'a.mac').write_text(code)
  subprocess.run(['z80asm','-fb','-oa.bin','a.mac'],cwd=p,stdout=subprocess.PIPE,check=True)
  return (p/'a.bin').read_bytes()
def check(guard=0xfca2,refresh=24,receiver=33,entry=122,landing=0xfd8c,record=0xf640,claim=None):
 spans=[(0xf400,0xf603),(0xf603,0xf603+refresh),(0xf61b,0xf61b+receiver),
        (record,0xf800),(0xf800,guard+32),(0xfd00,0xfd00+entry),
        (landing,0xfd96),(0xfdca,0xfdf5),(0xfdf5,0xfe00)]
 if not all(a<b<=c for (a,b),(c,d) in zip(spans,spans[1:])):raise ValueError('overlap')
 if claim:
  page,addr,length=claim
  lo=addr%16384
  hi=lo+length
  if length<1 or hi>16384:raise ValueError('invalid window')
  if page==63 and any(lo<b-0xc000 and hi>a-0xc000 for a,b in (spans[2],spans[5])):
   raise ValueError('physical alias')
 if guard<0xfca2 or entry<122 or landing!=0xfd8c or record!=0xf640:raise ValueError('anchor')
def build():
 # RC63 slice study profile. Verify these pinned symbols against the disk.
 syms=dict(USERSP=0xfbfd,VECTOR=0xfbf9,BDCF=0xfa26,SAVEA=0xfbfa,STATE=0xfbf8,TRIAL=0xfbfb,
           XTOP=0xfc22,ENTER0=0x4000,COLD=0xfbdc,WARM=0xfbe8,ALVIEW=0xf84e,
           DIRBUF=0xf95d,BV=0xf9dd,DPVIEW=0xf94e,WINDOW=0xfc22)
 switch=''.join(f'{k} EQU {v}\n' for k,v in syms.items())+(src/'switch.mac').read_text()
 landing=(src/'landing.mac').read_text()
 disk=(P(os.environ['LAB'])/'Banked-USB.ide').read_bytes()[:0x13000]
 for source,off in [(switch,0x5a00),(landing,0x5e00),((src/'install.mac').read_text(),0x6200)]:
  b=asm(source)
  assert disk[off:off+len(b)]==b,(hex(off),[(hex(i),x,y) for i,(x,y) in enumerate(zip(b,disk[off:])) if x!=y][:8])
 for hx in ('3e5a32a2fc','3aa2fcfe5a','1100fd01ca00edb0','1100f4010004edb0'):
  assert bytes.fromhex(hx) in disk
 body=(root.parent/'mmsirqswitch/bridge.mac').read_text()
 entry,isr=body[body.index('START:'):].split('ISR:')
 cold=(root.parent/'mmssig/restore.mac').read_text().split('ORG 0F603H\n')[1].split('        END')[0]
 n,r,e=map(len,[asm('        ORG 0F603H\n'+cold+'        END\n'),asm('        ORG 0F61BH\n'+isr),asm('        ORG 0FD00H\n'+entry+'        END\n')])
 check(syms['XTOP']+128,n,r,e)
 assert (n,r,e)==(24,33,122)
 landing=landing.replace('        DS 0FD8CH-$',entry+'        DS 0FD8CH-$').replace('JP 0F40FH\n        DS 0FD90H','JP START\n        DS 0FD90H')
 switch=switch.replace('JP Z,COLD','JP Z,0F603H').replace('LD (TRIAL),SP','JP 0FD43H\n        DB 0FBH').replace('RESUME: LD SP,(USERSP)','RESUME: JP 0FD59H\n        DB 0FBH')
 switch=switch.replace('        DS 0F640H-$','        DS 0F603H-$\n'+cold+'        DS 0F61BH-$\nISR:'+isr.split('        END\n')[0]+'        DS 0F640H-$')
 return asm(switch),asm(landing)
if __name__=='__main__':
 a,b=build()
 print('source switch and landing lengths',len(a),len(b))
 for case in [dict(guard=0xfce1),dict(guard=0xfda2),dict(refresh=25),dict(receiver=38),dict(entry=141),dict(landing=0xfd79),dict(record=0xf63b),dict(claim=(63,0x761a,2)),dict(claim=(63,0x7d79,1))]:
  try:check(**case)
  except ValueError:print('rejected',case)
  else:raise AssertionError(case)
 check(guard=0xfce0,receiver=37,entry=140)
 check(claim=(55,0x7d00,768))
 check(claim=(63,0x7d7a,18))
 print('exact boundaries and separate application page accepted')
