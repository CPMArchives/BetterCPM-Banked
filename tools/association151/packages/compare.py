"""Compare two complete build trees, each pinned to its release image catalog.

Run with PYTHONPATH=tools and arguments OLD_FIXED NEW_FIXED. Emits JSON.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from banked_ccp_media import START, SLOT
from banked_version import VERSION, startup_banner
from check_banked_install import files


def catalog(version):
    repo = Path(__file__).resolve().parents[3]
    rows = json.loads((repo/f'packaging/banked-{version}/qualified-images.json').read_text())
    return {r['profile']+'/'+r['image']:r['sha256'] for r in rows}


def compare(old, new):
    baseline, current = catalog('1.5.1'), catalog(VERSION)
    assert baseline.keys()==current.keys() and len(current)==20
    expected = {b'\0BANKED  TXT',b'\0INFO    COM',b'\0RCP     CPX',b'\0STAT    COM',b'\0VER     COM'}
    results = {}
    for name in sorted(current):
        mode, platform, image = name.split('/')
        before, after = [(tree/'composed'/name).read_bytes() for tree in (old,new)]
        assert sha256(before).hexdigest()==baseline[name]
        assert sha256(after).hexdigest()==current[name]
        assert before[START:START+SLOT]==after[START:START+SLOT]
        assert set(re.findall(rb'Banked ([0-9]+(?:\.[0-9]+)+)',after))=={VERSION.encode()}
        prior, revised = [files(data,131072,512) for data in (before,after)]
        assert prior.keys()==revised.keys()
        assert {k for k in prior if prior[k]!=revised[k]}==expected
        components = Path('profiles')/(mode+'-out')/platform/'new.json'
        a,b = [json.loads((tree/components).read_text())['components'] for tree in (old,new)]
        assert a.keys()==b.keys()
        for k in a:
            assert {f:v for f,v in a[k].items() if f!='sha256'}=={f:v for f,v in b[k].items() if f!='sha256'},(name,k)
        changed = sorted(k for k in a if a[k]!=b[k])
        console = b['console']
        start = 32768+console['offset']
        end = start+console['size']
        linear = 'cpmsim' in platform
        old_label = b'1.4 cpmsim linear' if linear else b'1.4 HBIOS study'
        assert before[start:end].count(old_label)==1
        assert before[start:end].replace(old_label,startup_banner(linear).encode())==after[start:end]
        results[name] = dict(previous=baseline[name],candidate=current[name],changed_components=changed,
                             console_bytes=console['size'],capacity=console['capacity'])
    return dict(unchanged_ccp=True,unchanged_component_layout=True,console_only_banner=True,
                changed_user_zero_files=sorted(k[1:9].decode().strip()+'.'+k[9:].decode() for k in expected),
                images=results)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2))
