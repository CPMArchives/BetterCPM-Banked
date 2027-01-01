"""Reproduce one isolated test stage. Never edit the source checkout."""
from hashlib import sha256
from pathlib import Path
import json,shutil,subprocess,sys
here=Path(__file__).resolve().parent
root=here.parents[2]
variant=sys.argv[1]
pins=json.loads((here/'pins.json').read_text())[variant]
out=Path(sys.argv[2]).resolve()
if out.is_relative_to(root):
 raise SystemExit('Use a new scratch directory outside the source checkout')
out.mkdir()
shutil.copytree(root/'tools',out/'tools',ignore=shutil.ignore_patterns('__pycache__'))
for n in ('sdk','profiles','specifications','metadata','src','third_party','study','docs','build','assets'):
 if (root/n).exists():(out/n).symlink_to(root/n)
for phase in (0,1):
 if phase:subprocess.run(['git','apply','--no-index',here/(variant+'.patch')],cwd=out,check=True)
 for key,expected in pins.items():
  p=out/key
  if sha256(p.read_bytes() if p.exists() else b'').hexdigest()!=expected[phase]:
   raise ValueError(f'Stage mismatch {key} at phase {phase}')
