"""Make a portable packet only after all live checks pass."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from shutil import copytree

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
if out.exists():raise SystemExit('Use a new destination')
def check(folder):
    subprocess.run([sys.executable,'-B',here/'check.py',folder],check=True)
check(root)
with tempfile.TemporaryDirectory() as tmp:
    packet=Path(tmp)
    hashes=[]
    for mode in ['base','tc']:
        dest=packet/mode/'logs'
        dest.mkdir(parents=True)
        for p in sorted((root/mode/'logs').glob('*.txt')):
            if '-mms-' in p.name:continue
            text=p.read_text()
            # The association harness announces its temporary directory.
            text=re.sub(r'^/(?:private/)?tmp/[^\n]+\n','',text,count=1)
            if re.search(r'/(Users|tmp|private|home)/',text):raise ValueError(p)
            (dest/p.name).write_text(text)
        for p in sorted((root/(mode+'-out')).iterdir()):
            for f in [p/'complete.img',p/'new.json',*sorted((p/'providers').glob('*.img'))]:
                hashes.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(root)))
            (packet/p.relative_to(root)).mkdir(parents=True)
            (packet/p.relative_to(root)/'new.json').write_bytes((p/'new.json').read_bytes())
    (packet/'images.sha256').write_text('\n'.join(hashes)+'\n')
    check(packet)
    copytree(packet,out)
