"""Cross-check final media boots, independently rebuilt images and shell controls."""
from pathlib import Path
from hashlib import sha256
import json
import sys

lab, out = map(Path, sys.argv[1:])
assert __debug__
out.mkdir(exist_ok=True)
def digest(path):
    return sha256(path.read_bytes()).hexdigest()

results = {}
for platform in ('cpmsim','romwbw'):
    for k in ('63','62'):
        key = platform+k
        build = platform+'-'+k+'-build'
        images = [lab/n/build/'disk.img' for n in ('c','clean','linked')]
        assert len(set(map(digest,images)))==1
        parts = ('common','mms-fixed') if k=='63' else ('common',)
        for base in (lab/'clean/control'/build, lab/'c'/build):
            component = json.loads((base/'full-map.json').read_text())['components']
            for name in parts:
                row = component[name]
                address = 32768+row['offset']
                data = (base/'disk.img').read_bytes()[address:address+row['size']]
                assert sha256(data).hexdigest()==row['sha256']
                if base.parent.name=='control':
                    results.setdefault(key,{})[name]=row['sha256']
                assert results[key][name]==row['sha256']
        filename = 'Banked-Boot.img' if platform=='romwbw' else (
            'disks/drivea.dsk' if k=='63' else '62/disks/drivea.dsk')
        release = digest(lab/'delivery'/filename)
        assert release == digest(lab/'media'/filename)
        if platform=='cpmsim':
            assert release == digest(images[0])
        log = (lab/(key+'.log')).read_text()
        assert release in log and log.endswith('PASS '+platform+' '+k+'\n')
        raw = (lab/key/'console.serial').read_bytes()
        expected = b'PASS 64512 through FCFFh' if k=='63' else b'62 KiB COM passed'
        assert expected in raw and b'Pop 1' in raw and b'Association saved' in raw
        assert b'NEST FAILED' not in raw
        (out/(key+'-media.serial')).write_bytes(raw)
        (out/(key+'-media.log')).write_text(log)
        results[key].update(packaged=release, test_disk=digest(images[0]),
                            media_trace=sha256(raw).hexdigest())
        log = (lab/('s'+key+'.log')).read_text()
        assert release in log and log.endswith('PASS '+platform+' '+k+'\n')
        raw = (lab/('s'+key)/'console.serial').read_bytes()
        assert raw.count(b'SH IO') >= 2 and b'Shell request refused' in raw
        assert b'ECP budget' in raw and b'Pop 10' in raw and b'Pop 12' in raw
        assert b'> STRAY' not in raw and b'NEST FAILED' not in raw and expected in raw
        (out/(key+'-session.serial')).write_bytes(raw)
        (out/(key+'-session.log')).write_text(log)
        results[key]['session_trace'] = sha256(raw).hexdigest()
        if platform=='cpmsim':
            for suite in ('ext','spoil'):
                log = (lab/(suite+k+'.log')).read_text()
                if suite=='ext':
                    assert log.endswith('PASS '+k+'\n')
                    log = log[log.index('ver /v TPA available:'):]
                else:
                    assert 'PASS helper '+k in log
                    if k=='63':assert 'PASS missing 63' in log
                (out/(key+'-'+suite+'.log')).write_text(''.join(line.rstrip()+'\n' for line in log.splitlines()))
(out/'media.json').write_text(json.dumps(results,indent=2)+'\n')
print('Verified all four media boots, independent rebuilds and resident controls')
