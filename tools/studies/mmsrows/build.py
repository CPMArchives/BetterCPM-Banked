from pathlib import Path as P
from check_banked_calls import assemble,ROOT
from tempfile import TemporaryDirectory
import sys
rc=sys.argv[1]=='rc'
d=P(__file__).resolve().parent
src=(ROOT/'src/rsx/fdf.mac').read_text()
def part(a,b):
 return src[src.index('\n'+a)+1:src.index('\n'+b,src.index('\n'+a)+1)+1]
s=(ROOT/'src/banked/fdf.mac').read_text().replace('        INCLUDE fdf-map.inc',part('FD_BAD:','FD_SUPER:')).replace('        INCLUDE fdf-size.inc',part('FD_GETSIZE:','        .DEPHASE'))
variant=sys.argv[2]
assert variant in ('rebuild','direct')
def local(name):return (d/(name+'.mac')).read_text()
start=s[:s.index('FD_MAP:')]+local('resolve')+local(variant)
if variant=='direct':
 s=start+s[s.index('        LD (FD_SECTOR),A'):s.index('FD_GETSIZE:')].replace('(IX+16)','(IX-2)')+s[s.index('FD_INDEX:'):]
else:
 s=start+s[s.index('        POP DE',s.index('FD_PTRGOOD:')):].replace('JR NZ,FD_BAD','JP NZ,FD_BAD').replace('        END','TEMP: DS 64\n        END')
t=(d.parent/'mmsfdf/probe.mac').read_text()
t=t.replace('0110H','1').replace('0250H','16').replace('0111H','0')
t=t[:t.index('        LD A,(TRACK)\n        AND 3')]+"""        LD A,(REC)
        ADD A,E
MOD15:  CP 15
        JR C,SLOT
        SUB 15
        JR MOD15
SLOT:   INC A
        LD L,A
        LD H,0
        PUSH HL
        POP IX
"""+t[t.index('        LD A,(REC)',t.index('SLOT:')):]
t=t.replace('TABLES: DW 0110H,0160H,01B0H,0200H','')
if rc:
 t=t.replace('        CALL 0240H\n        PUSH AF','''        LD A,61
        OUT (121),A
        CALL 0240H
        PUSH AF
        LD A,53
        OUT (121),A''')
page,app,port=(60,52,120) if rc else (3,1,21)
with TemporaryDirectory() as tmp:
 def build(name,src,addr=256):
  P(name+'.mac').write_text(src)
  return assemble(P(tmp),'z80asm',name,src,addr)[0]
 base=512 if variant=='direct' else 256
 code=build('mapper',f'FDFBASE EQU {base}\n'+s,base)
 print(variant,len(code),flush=True)
 assert len(code)<=1024-base
 P('fdf.bin').write_bytes(code.ljust(1024-base,b'\xa5'))
 t=f'PAGE EQU {page}\nAPP EQU {app}\nPORT EQU {port}\n'+t.replace('CALL 0240H',f'CALL {base}')
 P('probe.bin').write_bytes(build('probe',t))
 row=t[:t.index('        LD IX,1')]+local('row')+t[t.index('BRIDGE:'):t.index('LAST:')]+'LAST:\n        END\n'
 P('row.bin').write_bytes(build('rowprobe',row))
if variant=='direct':
 g=P('gen.py')
 z=g.read_text().replace(' LD DE,0100H\n        LD BC,{len(data)+768}',' LD DE,0200H\n        LD BC,{len(data)+512}')
 assert 'len(data)+512' in z
 g.write_text(z)
f=P('run.py')
s=f.read_text().replace("   run('big','PASS 64512')\n   def probe",'''   if n==0:
    run("config /set b "+("usb0" if rc else "host")+" mmi008","Drive changed")
    if not rc:run('config /set m ram','Drive changed')
    for command,match in [(('c:' if rc else 'm:'),''),('a:config /swap a b','Drive changed'),('b:rowcheck a','ROW PASS'),('b:config /swap a b','Drive changed')]:
     print(command,flush=True)
     t.type_command(command)
     if match:t.expect(match,15)
     t.expect(r'\\r[CM]0(?: \\[ROOT\\])?> _ \\r[CM]0',15)
    run('a:')
   for letter in 'bcdefghijklmnop':
    run('config /set '+letter+' '+('usb0' if rc else 'host')+' mmf055','Drive changed')
   run("config /set p "+("usb0" if rc else "host")+" mmi008","Drive changed")
   run("rowcheck p","ROW PASS")
   run("config /set p off","Drive changed")
   run("rowcheck o","ROW PASS")
   run("config /set p "+("usb0" if rc else "host")+" mmf055","Drive changed")
   run('big','PASS 64512')
   def probe''').replace("   elif match:t.expect(match,600 if 'MMS' in match else 160)","   elif match:t.expect(match,600 if 'MMS' in match else 18)")
s=s.replace(" print('pages',", " put(b'ROWCHECKCOM',Path('row.bin').read_bytes())\n print('pages',")
f.write_text(s)
