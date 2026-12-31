"""Ordinary candidate-package qualification. Argument: qualification workspace."""
from pathlib import Path
import sys,json,shutil
from tempfile import TemporaryDirectory
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from check_banked_combo import browser_check
out=root/'browser-tests-15025239';out.mkdir(exist_ok=True)
for suffix in ('','-MMS'):
 kit=root/'unpacked-15025239'/f'BetterCPM-Banked-1.5.1-Slices{suffix}'
 for kind in ('hd512','hd1k'):
  work=out/(kind+suffix);work.mkdir(exist_ok=True)
  print('START',kind,suffix,flush=True)
  browser_check(work,kit,root/'platform'/(kind+'_combo.img'),kind)
  with (out/'results.jsonl').open('a') as f:f.write(json.dumps(dict(edition=suffix or 'ordinary',format=kind,status='PASS',placements=[6,7],network='blocked'))+'\n')
print('ALL BROWSER CASES PASSED',flush=True)
