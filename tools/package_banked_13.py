"""Package verified 62K, ordinary 63K and MMS outputs without publishing."""
from pathlib import Path
from zipfile import ZipFile
import argparse
from build_banked_candidate import archive, manifest, digest, ROOT


def pack(runtime, media, dest):
    expected = '804336192ca3460740c0cb0ae1effaa85237a62da8e81ac191b0ccaf04225778'
    if digest(runtime.read_bytes()) != expected:
        raise ValueError('Expected the published Banked 1.3 R2 cpmsim source kit')
    with ZipFile(runtime) as z:
        inputs = {n.split('/', 1)[1]: z.read(n) for n in z.namelist()
                  if n.split('/', 1)[1].startswith(('licenses/', 'runtime/'))}
    common = {n:v for n,v in inputs.items() if n.startswith('licenses/')}
    common['RELEASE.md'] = (ROOT/'docs/releases/BANKED-1.3.1.md').read_bytes()
    common['MMS.md'] = (ROOT/'docs/user/MMS.md').read_bytes()
    for name in ('ASSOCIATIONS.md', 'SHELLS.md', 'SHELLS.svg', 'SHELLS.mmd', 'TCAP-BANKED.md'):
        common[name] = (ROOT/'docs/user'/name).read_bytes()
    reference = b'https://github.com/CPMArchives/BetterCPM-Banked/blob/74977b9e8301b354ca3abdcca490b32791fd6a55/'
    common['TCAP-BANKED.md'] = common['TCAP-BANKED.md'].replace(
        b'](../../', b'](' + reference).replace(b'](../engineering/', b'](' + reference + b'docs/engineering/')
    dest.mkdir()
    linear = {**common, **inputs}
    linear['Start.command'] = (ROOT/'packaging/banked-1.3/Start.command').read_bytes()
    for profile, name in [('62','62.dsk'), ('63','plain/disks/drivea.dsk'), ('mms','enabled/disks/drivea.dsk')]:
        linear[f'factory/{profile}/drivea.dsk'] = (media/name).read_bytes()
    archive(dest, 'cpmsim', linear, '1.3.1')
    for variant, suffix in [('plain',''), ('enabled','-MMS')]:
        work = media/variant
        for name, kind in [('Slices','Slice'),('Standalone','RomWBW')]:
            with ZipFile(work/f'BetterCPM-Banked-{kind}-Preview.zip') as z:
                files = {n:z.read(n) for n in z.namelist()}
            if kind == 'Slice':
                files['README.txt'] = (ROOT/'docs/user/INSTALL-SLICES.md').read_bytes()
            else:
                files['INSTALL.txt'] = (ROOT/'docs/user/INSTALL-ROMWBW.md').read_bytes()
            if suffix:
                key = 'README.txt' if kind == 'Slice' else 'INSTALL.txt'
                files[key] = common['MMS.md'] + b'\n' + files[key]
            files['memory-budget.json'] = (work/'memory-budget.json').read_bytes()
            archive(dest, name+suffix, {**common, **files}, '1.3.1')
    with ZipFile(media/'enabled/MMS-SDK.zip') as z:
        files = {n:z.read(n) for n in z.namelist()}
    guide = (ROOT/'docs/programmers/MMS.md').read_text()
    guide = guide.replace('../../specifications/', '').replace('../../sdk/banked/mms/', '')
    guide = guide.replace('../../src/banked/mms/free.mac', 'free.mac')
    guide = guide.replace('../../src/banked/mms/README.md',
                          'https://github.com/CPMArchives/BetterCPM-Banked/blob/main/src/banked/mms/README.md')
    files['free.mac'] = (ROOT/'src/banked/mms/free.mac').read_bytes()
    files['PROGRAMMING.md'] = guide.encode()
    with ZipFile(media/'enabled/Shell-SDK.zip') as z:
        files.update({'shell/'+n:z.read(n) for n in z.namelist()})
    for n in ('README.md','demo.mac','regions.inc'):
        files['tcap/'+n] = (ROOT/'sdk/banked/tcap'/n).read_bytes()
    files['tcap/README.md'] = files['tcap/README.md'].replace(
        b'../../../src/utilities/common/tcap2.inc', b'tcap2.inc')
    files['tcap/tcap2.inc'] = (ROOT/'src/utilities/common/tcap2.inc').read_bytes()
    archive(dest, 'SDK', {**common, **files}, '1.3.1')
    (dest/'SHA256SUMS').write_bytes(manifest({p.name:p.read_bytes() for p in dest.glob('*.zip')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('runtime', 'media', 'dest'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    pack(args.runtime, args.media, args.dest)
