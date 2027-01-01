"""Check real startup transcripts, not just later VER output, and tie them to release media."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
from zipfile import ZipFile

from banked_version import PRODUCT, VERSION


def startup(data, platform):
    """Require both guest lines in order, even when a later command prints a good version."""
    prefix = (PRODUCT+' '+platform).encode()
    info = ('Banked '+VERSION+'   A0: system').encode()
    lines = [line.strip() for line in data.splitlines()]
    versions = set(re.findall(rb'Banked ([0-9]+(?:\.[0-9]+)+)',data))
    assert versions == {VERSION.encode()}, versions
    def first(predicate):
        return next((i for i,line in enumerate(lines) if predicate(line)),None)
    position = first(lambda line: line==prefix)
    command = first(lambda line: line.endswith(b'A0:INFO'))
    output = first(lambda line: line.startswith(info))
    assert None not in (position,command,output) and position < command < output
    assert b'HBIOS study' not in data


def audit(root, images, revision):
    assert __debug__
    preview = root/'preview'
    records = json.loads((preview/'browser.json').read_text())
    media = json.loads((preview/'media.json').read_text())
    profiles = {'mms':'tc/cpmsim-63','62':'base/cpmsim-62','63':'plain/cpmsim-63','rom':'plain/romwbw-63'}
    assert len(records)==len(media)==8
    assert {(r['profile'],r['encoding']) for r in records}=={(p,e) for p in profiles for e in ('bin','raw')}
    tests = (root/'live.log').read_text().splitlines()
    assert tests.count('PASS 42 Explore examples gzip, sequential')==1
    assert tests.count('PASS 42 Explore examples raw, fresh sessions')==1
    for row in records:
        key, ext = row['profile'],row['encoding']
        platform = 'RomWBW' if key=='rom' else 'cpmsim'
        startup(row['startup'].encode(),platform)
        assert set(row['checks'])=={'VER','VER /V','TYPE BANKED.TXT','STAT MEM'}
        assert all(PRODUCT in line for line in row['checks'].values())
        name = f'banked-{VERSION}-{key}.{ext}'
        data = (preview/'website/live'/name).read_bytes()
        assert sha256(data).hexdigest()==row['sha256']==media[name]['sha256']
        image = gzip.decompress(data) if ext=='bin' else data.ljust(8519680,b'\xe5')
        assert sha256(image).hexdigest()==images[profiles[key]+'/complete.img']==media[name]['disk']
    for key in profiles:
        for encoding in ('gzip','raw'):
            assert tests.count(f'PASS startup {key} {encoding}')==1
    for k in ('62','63'):
        for fmt in ('gzip','E5 padding'):
            assert f'PASS {k} {fmt}' in tests
    folders = {'launcher-tests-v4':8,'standalone-tests':4,'slice-tests':4,'native-parallel':24,'shell-validation':24}
    for folder,count in folders.items():
        logs = list((root/folder).glob('*.terminal'))
        assert len(logs)==count,(folder,len(logs))
        for path in logs:
            platform = 'cpmsim' if folder=='launcher-tests-v4' or 'cpmsim' in path.name else 'RomWBW'
            startup(path.read_bytes(),platform)
    for name,digest in images.items():
        assert sha256((root/'replay/composed'/name).read_bytes()).hexdigest()==digest
    for path in (root/'verified').glob('*.zip'):
        assert path.read_bytes()==(root/'replay-zips'/path.name).read_bytes()
        with ZipFile(path) as z:
            assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
            prefix = path.stem+'/'
            assert all(n.startswith(prefix) and '..' not in Path(n).parts for n in z.namelist())
            sums = z.read(prefix+'SHA256SUMS').decode().splitlines()
            members = {n for n in z.namelist() if not n.endswith('/') and n!=prefix+'SHA256SUMS'}
            assert len(members)==len(sums)
            for line in sums:
                h,n = line.split(None,1)
                members.remove(prefix+n)
                assert sha256(z.read(prefix+n)).hexdigest()==h,n
            assert revision in z.read(prefix+'SOURCE.txt').decode()
            assert z.read(prefix+'image-provenance.json')==(root/'verified/provenance.json').read_bytes()
    return dict(cold_boot_transcripts=sum(folders.values()),live_browser_boots=len(records),
                explore_examples_per_encoding=42,reproduced_packages=6,reproduced_images=len(images))
