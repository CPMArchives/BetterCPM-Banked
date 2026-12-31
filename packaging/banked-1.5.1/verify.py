"""Read-only developer checks of 1.5.1 archives, private media and both VER paths."""
from binascii import crc_hqx
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
SIZE = 8519680
EVIDENCE = ROOT/'docs/engineering/evidence/2026-12-31-ccp151'


def digest(data):
    return sha256(data).hexdigest()


def check_sums(files):
    expected = {n: h for h,n in (row.split('  ',1) for row in files['SHA256SUMS'].decode().splitlines())}
    assert expected == {n:digest(data) for n,data in files.items() if n != 'SHA256SUMS'}


def read_a0(disk, modern=False):
    # HD1K uses a different reserved sector count. Each extent holds up to 32 KiB.
    base = 16384 if modern else 131072
    result = {}
    for pos in range(base,base+512*32,32):
        row = disk[pos:pos+32]
        if row[0] != 0:
            continue
        name = bytes(b&127 for b in row[1:12]).decode('ascii')
        name = name[:8].rstrip()+'.'+name[8:].rstrip()
        assert name != 'MINI.CCP'
        if name not in ('RCP.CPX','VER.COM','BANKED.TXT','B2HI.SYS','B2LO.SYS','B2HI.BAK','B2LO.BAK'):
            continue
        assert name not in result, name
        data = bytearray()
        for slot in range(16,32,2):
            block = int.from_bytes(row[slot:slot+2],'little')
            if block:
                data += disk[base+4096*block:base+4096*(block+1)]
        result[name] = bytes(data[:128*((row[12]&1)*128+row[15])])
    return result


def check_media(data, modern=False):
    files = read_a0(data,modern)
    assert files['VER.COM'].count(b'1.5.1') == 5
    assert b'BetterCP/M Banked 1.5.1' in files['BANKED.TXT']
    rcp = files['RCP.CPX']
    assert rcp[:5] == b'BCPX\x02'
    code = rcp[int.from_bytes(rcp[24:26],'little'):int.from_bytes(rcp[30:32],'little')]
    assert code.count(b'BetterCP/M Banked 1.5.1') == 1
    assert sum(code)%65536 == int.from_bytes(rcp[44:46],'little')
    end = rcp.rindex(b'BP\x02\x01BCPB-CPX-ABI-1.0')+20
    assert crc_hqx(rcp[:end],65535) == int.from_bytes(rcp[end:end+2],'little')
    parts = {}
    for stem in ('B2HI','B2LO'):
        if stem+'.SYS' in files:
            segment = files[stem+'.SYS']
            assert len(segment) == 8192 and segment == files[stem+'.BAK']
            parts[stem] = digest(segment)
    assert parts
    return parts


def verify(folder, composed, revision):
    hashes = json.loads((EVIDENCE/'images.json').read_text())
    archives = {p.name:p.read_bytes() for p in folder.glob('*.zip')}
    check_sums(dict(archives,SHA256SUMS=(folder/'SHA256SUMS').read_bytes()))
    assert len(archives) == 6
    seen = {}
    paired = {}
    result = {}
    for file in sorted(archives):
        prefix = Path(file).stem+'/'
        with ZipFile(folder/file) as z:
            assert all(n.startswith(prefix) for n in z.namelist())
            files = {n[len(prefix):]:z.read(n) for n in z.namelist()}
            assert len(files) == len(z.namelist())
        check_sums(files)
        assert revision.encode() in files['SOURCE.txt']
        assert 'ccp/mini.mac' not in files
        assert b'CCP DEFAULT' in files['CCP.md'] and b'298Eh' not in files['CCP-PROGRAMMING.md']
        result[file] = dict(entries=len(files),sha256=digest(archives[file]))
        if file.endswith('-SDK.zip'):
            assert b'../CCP.md' in files['ccp/README.md']
            continue
        provenance = json.loads(files['image-provenance.json'])
        for path, meta in provenance.items():
            group,profile,leaf = path.split('/')
            machine,k = profile.split('-')
            label = {'base':k+'-basic','plain':'63-plain','tc':'63-tcap'}[group]
            name = f'drivers/{label}/'+('' if leaf=='complete.img' else 'providers/')+leaf
            raw = files[name]
            source = (composed/path).read_bytes()
            assert meta['qualified_sha256'] == hashes[path] == digest(source)
            assert meta['release_sha256'] == digest(raw)
            assert len(raw) == SIZE and raw[:131072] == source[:131072]
            assert check_media(raw)
            if path in seen:
                assert seen[path] == digest(raw)
            seen[path] = digest(raw)
            if machine == 'romwbw' and leaf != 'complete.img':
                assert files[name[:-4]+'.ide'][1024:] == raw
        if file.endswith('-cpmsim.zip'):
            for boot,driver in [('63','63-plain'),('mms','63-tcap'),('62','62-basic')]:
                assert files[f'factory/{boot}/drivea.dsk'] == files[f'drivers/{driver}/complete.img']
        else:
            budget = json.loads(files['memory-budget.json'])
            assert (budget['bank0_remaining'],budget['largest_span']) == (961,553)
            high = '63-tcap' if '-MMS.' in file else '63-plain'
            expected = {}
            for profile in ('62-basic',high):
                expected.update(check_media(files[f'drivers/{profile}/complete.img']))
            assert len(expected) == 2
            for name in (['Banked-Boot.img'] if 'Standalone' in file else ['hd512_banked.img','hd1k_banked.img']):
                data = files[name]
                assert len(data) == {'Banked-Boot.img':16*SIZE,'hd512_banked.img':SIZE,'hd1k_banked.img':8388608}[name]
                assert check_media(data,name.startswith('hd1k')) == expected
                paired[file+'/'+name] = digest(data)
    assert set(seen) == set(hashes) and len(seen)==20 and len(paired)==6
    return dict(revision=revision,archives=result,stamped=seen,paired=paired)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    print(json.dumps(verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]),indent=2))
