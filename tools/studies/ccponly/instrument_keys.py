"""Run the repository observer builder against the packaged 1.3.1 runtime."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

here = Path(__file__).resolve().parent
source = (here.parents[1]/'build_cpmsim_stack_trace.py').read_text()
# The factory runtime contains no srctools. A relative make target avoids
# the upstream Makefile interpreting a space in the output name as a separator.
for old,new in [(",'cpmsim/srctools'",""),
                ("'SIM='+str(out/'cpmsim/cpmsim')","'SIM=../timed-ccp'"),
                ("binary=out/'cpmsim/cpmsim'","binary=out/'cpmsim/timed-ccp'")]:
    assert source.count(old)==1
    source=source.replace(old,new)
with TemporaryDirectory() as temp:
    w=Path(temp)
    probe = 'history_probe.h' if sys.argv[3:] == ['--history'] else 'keys.h'
    shutil.copyfile(here/probe,w/'cpmsim_stack_trace.h')
    (w/'build.py').write_text(source)
    subprocess.run([sys.executable,'-B',w/'build.py',sys.argv[1],'--output',sys.argv[2]],check=True)
