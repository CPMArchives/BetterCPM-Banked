from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble
from hashlib import sha256
import sys
root=P(__file__).resolve().parent
with TemporaryDirectory() as tmp:
 d,_=assemble(P(tmp),'z80asm','guard',(root/'guard.mac').read_text(),256)
assert d.count(bytes.fromhex('0eb4'))==1
print('guard',len(d),sha256(d).hexdigest())
P('detect.bin').write_bytes(d)
if 'negative' in sys.argv:
 for hexstr in ('42435042',):
  k=d.index(bytes.fromhex(hexstr))+3
  d=d[:k]+bytes([d[k]^1])+d[k+1:]
 P('negative.bin').write_bytes(d)
 p=P('run.py')
 s=p.read_text().replace(" put(b'DETECT", " put(b'NEG     COM',Path('negative.bin').read_bytes())\n put(b'DETECT").replace("   run('detect','DISC ')","   run('neg','DISC skipped')\n   run('detect','DISC ')")
 p.write_text(s)
 if 'strict' in sys.argv:
  p=P('run.py')
  s=p.read_text().replace(' a[o+0x11711:o+0x11713]=core()',""" if rc:
  assert a[0x61f6:0x6200]==bytes.fromhex('57a800000000f6fff6ff')
  a[0x61f8:0x61fc]=b'BCPB'
 else:
  assert a[0x8095:0x80a0]==bytes.fromhex('2100281100fd01cf02edb0')
  assert not any(a[0xaa4f:0xaa80])
  a[0xaa78:0xaa7c]=b'BCPB'
  a[0x809c]=0xfc
 a[o+0x11711:o+0x11713]=core()""")
  assert "b'BCPB'" in s
  p.write_text(s)
  if 'fault' in sys.argv:
   # Only the separate fault-injection disk contains writable marker tests.
   a=s.index("  def survey():")
   b=s.rindex(" finally:")
   s=s[:a]+"""  run('detect','DISC unavailable')
  run('admtst','MMS PASS')
  run('detect','DISC API 1.0')
  for i in range(4):
   run('bit'+str(i),'BIT FLIPPED')
   run('detect','DISC skipped')
   run('bit'+str(i),'BIT FLIPPED')
   run('detect','DISC API 1.0')
  run('bit0','BIT FLIPPED')
  run('detect','DISC skipped')
  run('cold')
  run('detect','DISC unavailable')
  run('admtst','MMS PASS')
  run('detect','DISC API 1.0')
  run('big','PASS 64512')
  run('edges','EDGES OK')
  print('PASS fault',tag,flush=True)
"""+s[b:]
   s=s.replace(" print('pages'", """ for i in range(4):
  put(('BIT'+str(i)+'    COM').encode(),Path('bit'+str(i)+'.bin').read_bytes())
 put(b'EDGES  '+b' COM',Path('edgecheck.bin').read_bytes())
 print('pages'""")
   p.write_text(s)
   with TemporaryDirectory() as tmp:
    for i in range(4):
     code,_=assemble(P(tmp),'z80asm','flip'+str(i),f"""        ASEG
        ORG 0100H
        LD HL,{0xfff8+i}
        LD A,(HL)
        XOR 1
        LD (HL),A
        LD DE,OK
        LD C,9
        CALL 5
        JP 0
OK:     DB 'BIT FLIPPED$'
        END
""",256)
     P(f'bit{i}.bin').write_bytes(code)
    # cpmsim has no HBIOS pointers. Check just the marker there.
    expected=bytes.fromhex('57a842435042f6fff6ff') if 'rc' in sys.argv else b'BCPB'
    start=0xfff6 if len(expected)==10 else 0xfff8
    code,_=assemble(P(tmp),'z80asm','edges',f"""        ASEG
        ORG 0100H
        LD HL,{start}
        LD DE,EXPECT
        LD B,{len(expected)}
NEXT:   LD A,(DE)
        CP (HL)
        JP NZ,0
        INC DE
        INC HL
        DJNZ NEXT
        LD DE,OK
        LD C,9
        CALL 5
        JP 0
EXPECT: DB {','.join(map(str,expected))}
OK:     DB 'EDGES OK$'
        END
""",256)
    P('edgecheck.bin').write_bytes(code)
  if 'restore' in sys.argv and 'rc' in sys.argv:
   with TemporaryDirectory() as tmp:
    fix,_=assemble(P(tmp),'z80asm','restore',(root/'restore.mac').read_text(),0xf603)
   assert len(fix)==24
   s=p.read_text().replace("  a[0x61f8:0x61fc]=b'BCPB'", """  a[0x61f8:0x61fc]=b'BCPB'
  assert a[0x5a33:0x5a36]==bytes.fromhex('cadcfb')
  assert a[0x5c03:0x5c40]==bytes([255])*61
  a[0x5a34:0x5a36]=bytes.fromhex('03f6')
  a[0x5c03:0x5c1b]=bytes.fromhex('"""+fix.hex()+"""')
  print('RC cold refresh 24 bytes',flush=True)""")
   p.write_text(s)
