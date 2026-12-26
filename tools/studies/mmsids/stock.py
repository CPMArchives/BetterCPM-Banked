"""Observe unmodified CONFIG with the original MMF015 descriptor."""
from pathlib import Path
p=Path('run.py')
r=p.read_text()
r=r[:r.index('  for n in range(2):')]+'''  device='usb0' if rc else 'host'
  cursor=len(t.data)
  run('config /set p '+device+' mmf015')
  response=t.data[cursor:].decode('latin1').splitlines()
  print('original MMF015',response[-9:],flush=True)
  assert b'Drive changed' not in t.data[cursor:]
'''+r[r.rindex(' finally:'):]
p.write_text(r)
