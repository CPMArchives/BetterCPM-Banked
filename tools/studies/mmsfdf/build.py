from pathlib import Path as P
from check_banked_calls import assemble,ROOT
from fdf_format import select_fdf
from tempfile import TemporaryDirectory
import sys
rc=sys.argv[1]=='rc'
d=P(__file__).resolve().parent
src=(ROOT/'src/rsx/fdf.mac').read_text()
def part(a,b):
 return src[src.index('\n'+a)+1:src.index('\n'+b,src.index('\n'+a)+1)+1]
s=(ROOT/'src/banked/fdf.mac').read_text().replace('        INCLUDE fdf-map.inc',part('FD_BAD:','FD_SUPER:')).replace('        INCLUDE fdf-size.inc',part('FD_GETSIZE:','        .DEPHASE'))
with TemporaryDirectory() as tmp:
 code,labels=assemble(P(tmp),'z80asm','mapper','FDFBASE EQU 576\nLY_TAB EQU 256\n'+s,576)
 page,app,port=(60,52,120) if rc else (3,1,21)
 guest,_=assemble(P(tmp),'z80asm','probe',f'PAGE EQU {page}\nAPP EQU {app}\nPORT EQU {port}\n'+(d/'probe.mac').read_text(),256)
 assert len(code)<=448 and len(guest)<4096
 fmt=select_fdf(ROOT/'metadata/DISK.FDF','MMF055')
 table=b''.join(bytes(16)+fmt.binding(i) for i in range(4))
 P('fdf.bin').write_bytes(table+code.ljust(448,b'\xa5'))
 P('probe.bin').write_bytes(guest)
 print('FDF code and stack',len(code),'binding tables',len(table),'gap',448-len(code),'client',len(guest),flush=True)
f=P('gen.py')
s=f.read_text().replace(' LD DE,0400H\n        LD BC,{len(data)}',' LD DE,0100H\n        LD BC,{len(data)+768}').replace('install=install[:-1]+data',"install=install[:-1]+Path('fdf.bin').read_bytes()+data")
assert 'len(data)+768' in s
f.write_text(s)
f=P('run.py')
s=f.read_text().replace(" print('pages',", (d/'media.inc').read_text()+" print('pages',")
s=s.replace("   def ask():", """   def probe():
    t.type_command('submit ask')
    t.expect('FDF (PASS|FAIL)',120)
    assert b'FDF FAIL' not in t.data
    for track in range(80):
     physical=fmt.raw_record_map()[track%32]
     image[(track*32+physical)*128+2]^=1
    with (w/('test.ide' if rc else 'disks/drivea.dsk')).open('rb') as disk:
     actual=bytearray()
     for number in blocks:
      disk.seek(directory+4096*number)
      actual.extend(disk.read(4096))
    assert actual==image
    print('verified all image bytes',len(actual),hx(actual),flush=True)
   def ask():""").replace("    t.type_command('submit ask')\n    t.expect(r'Read", "    probe()\n    t.expect(r'Read")
s=s.replace("  print('PASS',tag", """  assert t.data.count(b'FDF PASS')==4
  assert t.data.count(b'Both lines returned.')==4
  print('PASS',tag""")
f.write_text(s)
