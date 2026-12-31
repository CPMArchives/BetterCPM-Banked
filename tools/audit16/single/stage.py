"""Prepare a scratch composer directly from the released sources."""
from pathlib import Path
import sys, subprocess, shutil
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve()
if dest.is_relative_to(Path.cwd().resolve()) or dest.exists():
 raise SystemExit('Use a new directory outside the repository')
shutil.copytree('tools/ccp15',dest,ignore=shutil.ignore_patterns('__pycache__','stacks.inc'))
subprocess.run(['git','apply','--no-index',here/'single.patch'],cwd=dest,check=True)
for source in (here/'environment').iterdir():
 if source.is_file() and source.suffix in ('.inc','.py'):
  assert not (dest/source.name).exists()
  shutil.copyfile(source,dest/source.name)
