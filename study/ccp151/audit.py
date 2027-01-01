"""Check paired images, placement, removal and optional emulator run evidence."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from check_banked_cpx import DISKDEFS
from banked_ccp_media import START

if not __debug__:
    raise SystemExit('Assertions required')
root = Path(sys.argv[1]).resolve()
manifest = json.loads(Path('docs/engineering/evidence/2026-12-30-ccp15-correction/images.json').read_text())
def digest(data):
    return hashlib.sha256(data).hexdigest()

def directory(path):
    with TemporaryDirectory() as tmp:
        (Path(tmp)/'diskdefs').write_text(DISKDEFS)
        return subprocess.check_output(['cpmls','-T','raw','-f','bettercpm-romwbw',str(path)],
                                       cwd=tmp,text=True).lower().splitlines()

evidence = {'images':{},'boots':{}}
for path in sorted((root/'control').rglob('*.img')):
    name = str(path.relative_to(root/'control'))
    trial = root/'test'/name
    base, new = path.read_bytes(), trial.read_bytes()
    assert digest(base) == manifest[name]
    assert len(base) == len(new) and base != new
    listing = directory(path)
    listing.remove('mini.ccp')
    assert listing == directory(trial)
    for lo,hi in [(0x2493,0x2566),(0x288a,0x2ab3)]:
        pattern = bytes(i%256 for i in range(hi-lo))
        at = new.index(pattern, START+lo-0x1e00, START+lo-0x1e00+len(pattern)+16)
        assert base[at:at+len(pattern)] != pattern
    evidence['images'][name] = [digest(base),digest(new)]
assert len(evidence['images']) == 20
for side, expected, loops in [('control',197,(242,254)),('test',961,(232,244))]:
    log = (root/(side+'.log')).read_text()
    assert log.count('test bytes '+str(expected)) == 8
    writes = sorted(line for line in log.splitlines() if line.startswith("SIZE "))
    bank0 = (["SIZE 0x20dc 69 0x2121","SIZE 0x2493 151 0x252a","SIZE 0x288a 218 0x2964"]
             if side == 'control' else
             ["SIZE 0x20dc 77 0x2129","SIZE 0x2493 211 0x2566","SIZE 0x288a 553 0x2ab3"])
    for entry in bank0:
        assert writes.count(entry) == 8
    evidence[side+'_writes'] = sorted(set(writes))
    for length in loops:
        assert log.count('loop '+str(length)+' variables') == 4
if '--images-only' not in sys.argv:
    for machine in ('cpmsim','romwbw'):
        for group,k in [('base','63'),('base','62'),('tc','63'),('plain','63')]:
            name = f'{machine}-{group}-{k}'
            log = (root/(name+'.log')).read_text().splitlines()
            key = f'{group}/{machine}-{k}/drivers.img'
            assert log[0] == 'source '+evidence['images'][key][1]
            assert log[-1] == f'PASS {group} {machine} {k}'
            assert [l for l in log if l.startswith('b2stat ')] == ["b2stat '+'","b2stat '-'","b2stat '+'"]
            assert all(cmd+" '?'" in log for cmd in ('ccp mini','ccp default','ccp bad','ccp missing','show test'))
            evidence['boots'][name] = log
    for k in ('62','63'):
        log = (root/f'dual-{k}.log').read_text().splitlines()
        assert log[0] == 'source '+digest((root/f'dual/base/romwbw-{k}/drivers.img').read_bytes())
        assert log[-1] == f'DUAL PASS base romwbw {k}'
        evidence['boots']['dual-'+k] = log
print(json.dumps(evidence,indent=2))
