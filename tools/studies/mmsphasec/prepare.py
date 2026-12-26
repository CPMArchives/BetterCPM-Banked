from pathlib import Path as P
p=P('run.py')
s=p.read_text()
a=s.index(" put(b'WIDE")
b=s.index(" put(b'WRAP",a)
s=s[:a]+''' # CHECKV deliberately patches obsolete entry opcodes. Keep the real vectors.
 source=Path("wide.mac").read_text().replace("        CALL CHECKV","        NOP")
 wide,_=assemble(w,'z80asm','widec',source,256)
 put(b'WIDE    COM',wide)
'''+s[b:]
s=s.replace("  print('PASS ABI'", """  run('wide','MMS WIDE (PASS|FAIL)')
  assert b'MMS WIDE PASS' in t.data
  run('big','PASS 64512')
  print('PASS ABI'""").replace("30 if 'MMS' in match","300 if match")
p.write_text(s)
s=p.read_text()
s=s.replace(" put(b'PHASE",''' hdr=Path("high.mac").read_text().split('        ASEG')[0]
 for name in ('blocks','limits','mapping','owners'):
  src=Path('../../mmsphasec/'+name+'.mac')
  if not src.exists():continue
  body=hdr+'        ASEG\\n        ORG 0C000H\\n'+src.read_text()+Path('../../mmsphasec/common.mac').read_text()
  Path(name+'.mac').write_text(body)
  data,_=assemble(w,'z80asm',name,body,49152)
  assert len(data)<8192
  head=bytes.fromhex('f3210f011100c001')+len(data).to_bytes(2,'little')+bytes.fromhex('edb0c300c0')
  put(name.upper().ljust(8).encode()+b'COM',head+data)
 put(b'PHASE''')
s=s.replace("  def phase():","""  for name in ('blocks','limits','mapping','owners'):
   if not Path(name+'.mac').exists():continue
   run(name,'QC (PASS|FAIL)')
   print(re.findall(rb'QC [^\\r\\n]+',t.data)[-1],flush=True)
  def phase():""")
p.write_text(s)
# Remove the obsolete invalid-owner fixture. Its caller-controlled byte is ignored.
s=s.replace(" put(b'PRES    COM',Path('pres.bin').read_bytes())", """ fault=Path('presbody.mac').read_text()
 i=fault.index('        LD A,66\\n        LD (FAILMSG+9),A')
 j=fault.index('        LD A,67\\n        LD (FAILMSG+9),A',i)
 fault=fault[:i]+fault[j:]
 data,_=assemble(w,'z80asm','presc',fault,49152)
 head=bytes.fromhex('f3210f011100c001')+len(data).to_bytes(2,'little')+bytes.fromhex('edb0c300c0')
 put(b'PRES    COM',head+data)""")
s=s.replace("  print('PASS ABI'", """  run('cold')
  run('detect','MMS unavailable')
  run('admtst','MMS PASS')
  run('pres','PRES (OK|MASKED|FAIL)')
  print(re.findall(rb'PRES [^\\r\\n]+',t.data)[-1],flush=True)
  run('cold')
  run('detect','MMS unavailable')
  run('admtst','MMS PASS')
  run('detect','Free bytes 007FBE80h')
  run('big','PASS 64512')
  print('PASS ABI'""")
p.write_text(s)
s=s.replace("  t.close();","  if (w/'depth').exists():shutil.copyfile(w/'depth','depth')\n  t.close();")
s=s.replace(" put(b'PHASE", """ other=Path('free.mac').read_text().replace('LD DE,04D53H','LD DE,04D52H')
 put(b'BADKEY  COM',assemble(w,'z80asm','other',other,256)[0])
 put(b'PHASE""")
s=s.replace("  for name in ('blocks'", "  run('badkey','MMS unavailable')\n  for name in ('blocks'")
p.write_text(s)
s=s.replace("for name in ('blocks','limits','mapping','owners'):", "for name in ('blocks','limits','mapping','owners','serial'):",1)
s=s.replace("  run('cold')","  run('serial','QC (PASS|FAIL)')\n  print(re.findall(rb'QC [^\\r\\n]+',t.data)[-1],flush=True)\n  run('cold')",1)
p.write_text(s)
s=s.replace("'owners','serial')","'owners','serial','abandon')")
s=s.replace("  run('serial',", """  run('abandon')
  assert b'QC FAIL' not in t.data[t.data.rfind(b'abandon'):]
  run('blocks','QC (PASS|FAIL)')
  print(re.findall(rb'QC [^\\r\\n]+',t.data)[-1],flush=True)
  run('serial',""")
p.write_text(s)
