"""Run pristine Standard disks as secondary Banked volumes, one cold boot per probe."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import shutil
import sys
import tempfile
from zipfile import ZipFile
from audit_banked_cli import NAMES, probe
from pack_banked_utilities import INPUTS

def run(downloads, kit, sim):
    with tempfile.TemporaryDirectory() as folder:
        image=Path(folder)/'test'
        shutil.copytree(kit/'factory/basic/abi2/8000',image)
        routes={}
        for name, expected in INPUTS.items():
            if not name.endswith('cpmsim'):
                continue
            path=downloads/(name+'.zip')
            if sha256(path.read_bytes()).hexdigest()!=expected:
                raise ValueError(path)
            with ZipFile(path) as z:
                for f in z.namelist():
                    if not f.endswith('.dsk') or 'Work-' in f:
                        continue
                    d='h' if 'Distribution' in f else 'j' if 'NOAH' in f else 'i'
                    disk=image/f'drive{d}.dsk'
                    if disk.stat().st_size!=len(z.read(f)):
                        raise ValueError(f)
                    disk.write_bytes(z.read(f))
                    listing=subprocess.check_output(['cpmls','-T','raw','-f','banked',disk],cwd=Path(__file__).resolve().parents[1]/'sdk/banked',text=True)
                    for entry in listing.lower().split():
                        if entry.endswith('.com'):
                            routes[entry[:-4]]=d+'0:'
        if sorted(routes)!=NAMES:
            raise ValueError(routes)
        cases=[n+arg for n in NAMES for arg in ('',' /help',' /ver')]
        cases+=['rsx list','cpx list','stat mem','stat log','config /show','dup /check h:', 'dir p:','time /provider','ver /v','ndr /load b0:work.ndr','mount /l','pip p:tmp.txt=h:readme.txt','copy h:readme.txt p: /v','type h:readme.txt','era p:missing.txt','ren p:test.txt=missing.txt','noah /test p:missing.lbr','ted notes.txt','path /a p0:']
        def trial(case):
            result = probe(sim,image,True,routes[case.split()[0]]+case)
            output = re.sub(r'/[^ \n]+/disks/', '<test>/disks/',result['output'])
            result.update(output=output[:600], truncated=len(output)>600)
            return result
        with ThreadPoolExecutor(max_workers=4) as pool:
            return dict(zip(cases,pool.map(trial,cases)))

if __name__=='__main__':
    print(json.dumps(run(*(Path(s).resolve() for s in sys.argv[1:])),indent=2))
