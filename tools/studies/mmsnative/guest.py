from pathlib import Path as P
import subprocess,os
for name in ('wide','share'):
    p=P(name+'.mac')
    s=p.read_text()
    s=s[:s.index('        LD A,I')]+s[s.index('        LD A,1\n        LD (0B820H)'):]
    s=s[:s.index('ISR:')]+s[s.index('FAIL:'):]
    s=s[:s.index('        IM 1')]+s[s.index('        LD C,9\n        CALL 5'):]
    assert 'IM 2' not in s and '        EI' not in s
    p.write_text(s)
    subprocess.run(['z80asm','-fb','-o'+name+'.bin',p.name],check=True)
p=P('run.py')
s=p.read_text().replace("  if (w/'watch').exists():","  if (w/'native').exists():shutil.copyfile(w/'native','native')\n  if (w/'watch').exists():")
if os.getenv('FACTORY'):
    s=s.replace(" if rc:\n  assert hx(rom", " a=bytearray(factory.read_bytes())\n if rc:\n  assert hx(rom")
    assert s.count('a=bytearray(factory.read_bytes())')==2
    s=s[:s.index("  run('noslot'")]+"""  run('ver')
  run('dir')
  print('FACTORY PASS')
"""+s[s.index(' finally:\n  t.close()'):]
p.write_text(s)
if os.getenv('INPUT'):
    p=P('wide.mac')
    p.write_text(p.read_text().replace('PASS:   LD DE,GOOD','''PASS:   LD C,1
        CALL 5
        CP 051H
        JP NZ,FAIL
        LD DE,GOOD'''))
    subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
    p=P('run.py')
    s=p.read_text().replace("  run('wide',", """  def deliver():
   log=w/'native'
   while True:
    buf=log.read_bytes()
    if b'\\nmms ' in buf:
     os.write(t.master,b'Q')
     after=log.read_bytes()
     Path('send.txt').write_text('bulk completions before and after PTY write: %d %d\\n'%(buf.count(b'bulk '),after.count(b'bulk ')))
     return
    time.sleep(.0003)
  threading.Thread(target=deliver,daemon=True).start()
  run('wide',""")
    p.write_text(s)
