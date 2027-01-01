"""Create a private composer without changing released tools."""
from pathlib import Path
import shutil,sys,subprocess
dest=Path(sys.argv[1]).resolve()
if dest.is_relative_to(Path.cwd().resolve()) or dest.exists():
 raise SystemExit('Use a new scratch directory outside the repository')
shutil.copytree('tools/ccp15',dest,ignore=shutil.ignore_patterns('__pycache__'))
subprocess.run(['git','apply','--no-index',Path(__file__).resolve().with_name('owner.patch')],cwd=dest,check=True)
