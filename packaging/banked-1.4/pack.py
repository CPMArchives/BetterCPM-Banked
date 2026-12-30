"""Assemble 1.4.1 kits using the established factory layout and separate opt-in systems."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0, str(root/'tools'))
from package_banked_13 import pack
from build_banked_candidate import archive, manifest
from check_banked_hbios_62k import ide_header


def drivers(profiles, machine, tcap):
    items = {}
    for mode, k in [('base', 62), ('base', 63), ('tc', 63)]:
        if k == 63 and machine == 'romwbw' and tcap != (mode == 'tc'):
            continue
        source = profiles/(mode+'-out')/f'{machine}-{k}'
        folder = 'drivers/'+str(k)+('-tcap/' if mode == 'tc' else '-basic/')
        items[folder+'complete.img'] = (source/'complete.img').read_bytes()
        items[folder+'map.json'] = (source/'new.json').read_bytes()
        for p in sorted((source/'providers').iterdir()):
            if p.suffix not in ('.img', '.com', '.rsx'):
                continue
            dest = folder+'providers/'+p.name
            data = p.read_bytes()
            items[dest] = data
            if p.suffix == '.img' and machine == 'romwbw':
                items[dest[:-4]+'.ide'] = ide_header(data) + data
    return items


def main(runtime, factory, profiles, dest, revision):
    if not re.fullmatch('[0-9a-f]{40}', revision):
        raise ValueError('Expected the release source commit')
    url = 'https://github.com/CPMArchives/BetterCPM-Banked/blob/'+revision+'/'
    notes = (root/'docs/releases/BANKED-1.4.1.md').read_text()
    notes = notes.replace('](../../', ']('+url).replace('](../user/', ']('+url+'docs/user/')
    notes = notes.replace('](BANKED-1.4.md)', ']('+url+'docs/releases/BANKED-1.4.md)')
    dest.mkdir()
    with TemporaryDirectory() as tmp:
        staging = Path(tmp)/'kits'
        pack(runtime, factory, staging)
        for z in sorted(staging.glob('*.zip')):
            name = z.stem.removeprefix('BetterCPM-Banked-1.3-').removesuffix('-r2')
            with ZipFile(z) as kit:
                files = {n.split('/', 1)[1]:kit.read(n) for n in kit.namelist()}
            files['RELEASE.md'] = notes.encode()
            files['SOURCE.txt'] = ('BetterCP/M Banked 1.4.1\n'+url.replace('/blob/', '/commit/').rstrip('/')+'\n').encode()
            files['DRIVERS.md'] = (here/'DRIVERS.md').read_bytes()
            if name == 'SDK':
                for n in ('client.mac', 'leaf.py', 'crc.mac'):
                    files['drivers/'+n] = (root/'sdk/banked'/n).read_bytes()
                for p in (root/'src/banked/drivers').iterdir():
                    if p.suffix in ('.inc', '.mac'):
                        files['drivers/source/'+p.name] = p.read_bytes()
                files['drivers/README.md'] = (here/'SDK.md').read_bytes()
            else:
                files.update(drivers(profiles, 'cpmsim' if name=='cpmsim' else 'romwbw', name.endswith('-MMS')))
            archive(dest, name, files, '1.4.1')
    packages = {z.name:z.read_bytes() for z in dest.glob('*.zip')}
    if len(packages) != 6:
        raise ValueError('Expected six release kits')
    (dest/'SHA256SUMS').write_bytes(manifest(packages))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:5]), sys.argv[5])
