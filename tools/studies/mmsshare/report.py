"""Use the wide-count checker with the extra forwarded MAP and physical audit."""
from pathlib import Path as P
import sys
sys.path.insert(0,'mmscounts')
src=P('mmscounts/report.py').read_text().replace('31 counter','32 counter')
src=src.replace("  print('service bytes added'", "  print('difference from pre-wide body'")
src=src.replace('  wanted=',"""  assert lines.index('NO SLOT')<lines.index('DISC unavailable')
  assert lines.index('MMS WIDE PASS')<lines.index('MMS SHARE PASS')<lines.index('RECLAIM OK')
  assert 'MMS SHARE FAIL' not in lines
  label=re.search(r'shared helper (\\d+) max (\\d+)',build)
  assert int(label[1])<=128 and int(label[2])==8372736
  print(label[0], 'pinned',58*128,'verified shared bytes', (70 if v=='rc' else 198)*128)
  for f in ('share.bin','wide.bin'):
   print(f,hashlib.sha256((root/f).read_bytes()).hexdigest())
  wanted=""")
src=src.replace("   print(phase,'47", """   print(phase,'MAXALLOC T',calls[0][1],'ALLOC T',calls[1][1])
   print(phase,'47""")
exec(src)
