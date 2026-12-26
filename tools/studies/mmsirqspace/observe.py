from pathlib import Path
import sys,os
p=Path('run.py')
s=p.read_text()
if sys.argv[1]=='rc':
 from layout import build
 for label,blob in zip(('helper','landing'),build()):
  Path(label+'.bin').write_bytes(blob)
 idx=s.index(' assert len(sw)==768')
 s=s[:idx]+""" for label,offset in [('helper',0x5a00),('landing',0x5e00)]:
  source=Path(label+'.bin').read_bytes()
  assert a[offset:offset+len(source)]==source
  a[offset:offset+len(source)]=source
""" +s[idx:]
 s=s.replace("  t.close();",'''  if (w/'writes').exists():shutil.copyfile(w/'writes','writes')
  t.close();''')
if os.getenv('RESTART'):
 idx=s.index("  run('wide'")
 s=s[:idx]+"""  run('cold')
  run('detect','DISC unavailable')
  run('admtst','MMS PASS')
  run('detect','DISC API 1.0')
  run('big','PASS 64512')
"""+s[idx:]
p.write_text(s)
