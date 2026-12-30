"""Build an isolated CPMSIM from the Banked 1.3 R2 runtime source."""
from pathlib import Path
import shutil,subprocess,sys
base=Path(sys.argv[1]).resolve()
out=Path('runs/aux-src').resolve()
assert not out.exists()
for name in ('z80core','iodevices','cpmsim/srcsim'):
    shutil.copytree(base/name,out/name,ignore=shutil.ignore_patterns('*.o','*.d','.DS_Store'))
src=out/'cpmsim/srcsim'
io=src/'simio.c'
text=io.read_text()
assert '/tmp/.z80pack/cpmsim.auxin' in text
assert '#undef PIPES' in (src/'sim.h').read_text()
assert text.count('open("auxiliaryin.txt", O_RDONLY)')==1
io.write_text(text.replace('open("auxiliaryin.txt", O_RDONLY)','open("auxiliaryin.txt", O_RDONLY | O_NONBLOCK)'))
subprocess.run(['make','-j4','all','SIM='+str(out/'cpmsim/cpmsim')],cwd=src,check=True)
