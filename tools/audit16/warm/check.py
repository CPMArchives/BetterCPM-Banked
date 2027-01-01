"""Check the revision-bound build, warm call sites and observer transcripts."""
import hashlib
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit('Assertions required')
manifest, build, evidence = map(Path, sys.argv[1:])
sha = lambda data: hashlib.sha256(data).hexdigest()
assert sha(manifest.read_bytes()) == '34f7f52abc8d6cb04675b8efb4494e89003cf99a8e8fcef79b01d938bafd36d1'
images = {(r['profile'], r['image']): r['sha256'] for r in json.loads(manifest.read_text())}
assert len(images) == 20
for (key, name), digest in images.items():
    assert sha((build/'composed'/key/name).read_bytes()) == digest, (key, name)


def inspect(key):
    mode, machine = key.split('/')
    meta = json.loads((build/'profiles'/(mode+'-out')/machine/'new.json').read_text())
    assert meta['rsx']['slots'] == 7 and meta['common'] == 256+1024*int(key[-2:])
    assert meta['components'].get('mms-fixed', {}).get('size', 0) <= 512
    disk = (build/'composed'/key/'drivers.img').read_bytes()[32768:]

    def part(name):
        item = meta['components'][name]
        start = item['offset']
        return disk[start:start+item['size']]

    def word(data, i):
        return int.from_bytes(data[i:i+2], 'little')

    c = part('console')
    assert c[3] == c[15] == c[21] == 0xc3
    start = word(c, 4)
    a = start - 0x4c00
    assert a in (0xbb, 0xbd)
    warm = c[a:a+63]
    reject = word(c, 22)-0x4c00
    assert c[reject:reject+21] == bytes.fromhex(
        '31 00 74 fe 4f 11 0d 1e 28 03 11 23 1e 0e 09 cd 00 60 c3')+c[16:18]
    assert c[a-23:a-3] == bytes.fromhex(
        '31 00 74 3a 03 00 e6 fc f6 01 32 03 00 21 95 18 cb d6 3e 01')
    assert word(c, 16) == start-23
    assert warm[:9] == bytes.fromhex('31 00 74 cd 84 0f fe 5a c2')
    assert warm[11:17] == bytes.fromhex('cd 47 13 20 2f 3a')
    assert word(warm, 17) == meta['entry_guard']
    assert warm[19:44] == bytes.fromhex(
        'fe 5a 20 2d 3a 95 18 cb 57 28 07 af 32 36 4a cd 06 1e cd 03 49 cd d7 5a c2')
    assert warm[44:46] == warm[9:11]
    assert warm[46:55] == bytes.fromhex('11 ff ff 0e 25 cd 00 60 cd')
    assert warm[57:] == bytes.fromhex('31 00 40 c3 03 1e')
    clean = word(warm, 55)-0x4c00
    assert c[clean:clean+3] == b'\x21'+c[16:18]
    assert c[clean+3:clean+28] == bytes.fromhex(
        '22 01 00 af 32 48 00 32 81 6d 21 80 00 77 11 81 00 01 7f 00 ed b0 c3 00 46')
    assert part('replay')[:8] == bytes.fromhex('af 32 ec 18 3a 2e 6d c9')
    assert meta['components']['ndr-dispatch']['address'] == 0x1303
    assert part('ndr-dispatch')[0x44:0x46] == bytes.fromhex('af c9')
    assert part('astub')[3:6] == bytes.fromhex('c3 10 49')
    shell = part('ccp')
    assert shell[3:9] == bytes.fromhex('c3 32 1e c3 b9 20')
    assert shell[0x32:0x38] == bytes.fromhex('31 b0 70 c3 77 1e')
    assert shell[0x77:0x85] == bytes.fromhex('cd c3 2c cd 9f 2d cd 84 2d cd fc 1e 38 19')
    assert shell[0x2b9:0x2be] == bytes.fromhex('3a 4a 00 b7 c8')
    restart = word(part('DOWARM'), 1)
    assert restart in (0x1cb, 0x1cc)
    system = part('system')[restart-0x100:]
    assert system[43:47] == bytes.fromhex('cd 37 6e c2')
    assert system[49:53] == bytes.fromhex('cd 06 10 c2')
    assert system[47:49] == system[53:55]
    assert system[112] == 0xcd and system[115:118] == bytes.fromhex('c3 03 19')
    assert part('files')[10:18] == bytes.fromhex('11 5c 4a 0e 1a c3 00 60')
    return dict(restart=f'{restart:04x}', again=f'{start:04x}', settlement=f'{start+23:04x}',
                clean=f'{clean+0x4c00:04x}', handoff=f'{start+57:04x}')


def verify(row, restart):
    normal = restart+'/7400 1006/73fe 1903/7400 4c03/7400 0f84/73fe 1347/73fe'
    reject = '4c15/7400 0f84/73fe 1347/73fe 1e06/73fe* 20b9/73fe'
    suffix = ' 4903/73fe 5ad7/73fe 4600/73fe 1e03/4000'
    tail = ' 1e32/4000 1e77/70b0 2cc3/70ae 2d9f/70ae 2d84/70ae 1efc/70ae 1e85/70b0'
    assert set(row) == {'wret', 'wjump', 'wzero', 'wbios', 'wbig'}
    for name, trace in row.items():
        expected = reject+suffix+tail if name == 'wbig' else normal+suffix+'*'+tail
        assert trace == expected.split(), (name, trace)


profiles = {}
for machine in ('cpmsim', 'romwbw'):
    for line in (evidence/(machine+'.jsonl')).read_text().splitlines():
        record = json.loads(line)
        key = record['profile']
        assert key not in profiles and key.split('/')[1].startswith(machine+'-')
        assert record['image'] == images[key, 'drivers.img']
        profiles[key] = inspect(key)
        verify(record['traces'], profiles[key]['restart'])
assert len(profiles) == 8 and set(profiles) == {key for key, _ in images}
print(json.dumps(profiles, sort_keys=True, indent=2))
