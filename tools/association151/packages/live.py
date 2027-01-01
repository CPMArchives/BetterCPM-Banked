"""Build and test an isolated live preview without changing published download links."""
from pathlib import Path
from hashlib import sha256
import gzip
import json
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile

from banked_version import VERSION

repo = Path(__file__).resolve().parents[3]
workspace = Path(sys.argv[1]).resolve()
preview = workspace/'preview'
site = preview/'website'
live = site/'live'
live.mkdir(parents=True)
(preview/'tools').mkdir(exist_ok=True)
catalog = json.loads((repo/f'packaging/banked-{VERSION}/qualified-images.json').read_text())
hashes = {r['profile']: r['sha256'] for r in catalog if r['image']=='complete.img'}
profiles = {'mms':'tc/cpmsim-63', '62':'base/cpmsim-62',
            '63':'plain/cpmsim-63', 'rom':'plain/romwbw-63'}
adapter = (repo/'website/live/console.js').read_text().replace('1.5.1',VERSION)
for script in ['journal.js','romwbw.js','console.css']:
    shutil.copyfile(repo/'website/live'/script,live/script)
manifest = {}
for key, profile in profiles.items():
    kit = 'Slices' if key=='rom' else 'cpmsim'
    disk = 'drivers/63-plain/complete.img' if key=='rom' else f'factory/{key}/drivea.dsk'
    name = f'BetterCPM-Banked-{VERSION}-{kit}'
    with ZipFile(workspace/'verified'/(name+'.zip')) as archive:
        image = archive.read(name+'/'+disk)
    digest = sha256(image).hexdigest()
    if len(image)!=8519680 or digest!=hashes[profile]:
        raise ValueError(profile)
    adapter, count = re.subn(key+":'[0-9a-f]{64}'",key+":'"+digest+"'",adapter)
    if count!=1:
        raise ValueError('Expected one digest for '+key)
    for ext,data in [('bin',gzip.compress(image,mtime=0)),('raw',image.rstrip(b'\xe5'))]:
        file = live/f'banked-{VERSION}-{key}.{ext}'
        file.write_bytes(data)
        restored = gzip.decompress(data) if ext=='bin' else data.ljust(len(image),b'\xe5')
        if restored!=image:
            raise ValueError(file.name)
        manifest[file.name] = dict(sha256=sha256(data).hexdigest(),disk=digest,profile=profile)
(preview/'media.json').write_text(json.dumps(manifest,indent=2)+'\n')
(live/'console.js').write_text(adapter)
html = (repo/'website/index.html').read_text()
for title in ('Starting BetterCP/M Banked ', 'id="live-title">BetterCP/M Banked '):
    html = html.replace(title+'1.5.1',title+VERSION)
(site/'index.html').write_text(html)
runner = preview/'tools/check_banked_13_live.mjs'
shutil.copyfile(repo/'tools'/runner.name,runner)
subprocess.run(['node',runner,VERSION],check=True)
