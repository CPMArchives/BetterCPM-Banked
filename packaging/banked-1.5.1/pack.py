"""Package the matching 1.5.1 profiles without modifying the product implementation.

Inputs: six verified 1.4.1 distribution templates plus SHA256SUMS; the
20 composed images from tools/ccp15/build.sh; stock RCZ80_std.rom; output
(new directory); release source revision. Run from any directory with the
qualified z80asm and cpmtools on PATH. No network, physical media or publication.
"""
from binascii import crc_hqx
import struct
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from build_banked_candidate import archive, manifest
from build_banked_slices import export
from check_banked_cpx import DISKDEFS, SIZE, ide_header
from ccp15.dual import pair

TYPES = ('cpmsim', 'Slices', 'Slices-MMS', 'Standalone', 'Standalone-MMS', 'SDK')
PREVIOUS_MANIFEST = 'b3eca0ffc02757f71aecbdd5d7e5f62b571f5fe4471811ea8fd8ce829f2454ae'
BASELINE = '6398a999e5fade09dd5a44f167126935dc84f333'

def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_zip(path, prefix=''):
    with ZipFile(path) as z:
        return {n[len(prefix):]: z.read(n) for n in z.namelist() if not n.endswith('/') and n.startswith(prefix)}


def stamp_rcp(old):
    """Bare VER is resident. Keep the carrier layout, ABI binding and CP/M padding."""
    assert old[:6] == b'BCPX\x02\x01' and old[32:40] == b'RCP     '
    start = int.from_bytes(old[24:26], 'little')
    end = start + int.from_bytes(old[12:14], 'little')
    assert end == int.from_bytes(old[30:32], 'little')
    trailer = end + 8 * old[42]
    crc = trailer + 20
    assert old[trailer:trailer+4] == b'BP\x02\x01'
    assert crc_hqx(old[:crc], 65535) == int.from_bytes(old[crc:crc+2], 'little')
    assert sum(old[start:end]) % 65536 == int.from_bytes(old[44:46], 'little')
    label = b'BetterCP/M Banked 1.4.1'
    assert old[start:end].count(label) == 1
    data = bytearray(old)
    data[start:end] = old[start:end].replace(label, b'BetterCP/M Banked 1.5.1')
    struct.pack_into('<H', data, 44, sum(data[start:end]) % 65536)
    struct.pack_into('<H', data, crc, crc_hqx(data[:crc], 65535))
    return bytes(data)


def stamp(image, output):
    """Update both VER paths and BANKED.TXT, preserving system sectors."""
    original = image.read_bytes()
    assert len(original) == SIZE
    data = original
    with TemporaryDirectory() as temp:
        w = Path(temp)
        (w/'diskdefs').write_text(DISKDEFS)
        def extract(source, stem, dest):
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(source),'0:'+stem,dest],cwd=w,check=True)
            return (w/dest).read_bytes()
        expected = {}
        for stem in ('VER.COM','BANKED.TXT','RCP.CPX'):
            old = extract(image,stem,'old-'+stem)
            assert old.count(b'1.4.1') == (5 if stem == 'VER.COM' else 1), stem
            assert data.count(old) == 1, (image,stem,'file is not a uniquely contiguous extent')
            new = stamp_rcp(old) if stem == 'RCP.CPX' else old.replace(b'1.4.1',b'1.5.1')
            off = data.index(old)
            assert off >= 131072
            data = data[:off]+new+data[off+len(old):]
            expected[stem] = new
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_bytes(data)
        for stem, new in expected.items():
            assert extract(output,stem,'new-'+stem) == new
    assert data[:131072] == original[:131072]
    assert len(data) == len(original)
    return {'qualified_sha256': sha(original), 'release_sha256': sha(data)}


# EA-136-01/02: repair inherited operator and SDK documentation. The product,
# media, installer scripts and executable SDK sources are not changed.
MMS_REVIEW_REV = 'c72d386f37df92fa965515a2c09e0655c0dbd242'
FAMILY_REV = 'b3b38866fa1f3dc26eff01507736b6cc2670b152'
MMS_DECISIONS = {
    '2026-12-25-mms-q7-lifetime-approval': 'EDR-0908',
    '2026-12-25-mms-q76-approval': 'EDR-0911',
    '2026-12-26-mms-q10-binding': 'EDR-1034',
    '2026-12-26-mms-q10-placement': 'EDR-1039',
    '2026-12-26-mms-q10-irq-contract': 'EDR-1038',
    '2026-12-26-mms-q10-failure': 'EDR-1036',
    '2026-12-26-mms-q10-authority': 'EDR-1033',
    '2026-12-26-mms-q10-detail': 'EDR-1035',
    '2026-12-26-mms-q10-sdk': 'EDR-1040',
}


def correct_docs(files, name, revision):
    banked = 'https://github.com/CPMArchives/BetterCPM-Banked/'
    family = 'https://github.com/CPMArchives/BetterCPM/'
    for key in ('SHELLS.md', 'shell/SHELLS.md', 'ASSOCIATIONS.md'):
        if key in files:
            files[key] = files[key].replace(b'Banked 1.4', b'Banked 1.5.1')
    if name.startswith('Standalone'):
        files['INSTALL.txt'] = files['INSTALL.txt'].replace(b'version 1.4', b'version 1.5.1')
    elif name.startswith('Slices'):
        files['README.txt'] = (files['README.txt'].replace(b'Version 1.4', b'Version 1.5.1')
                               .replace(b'## 1.4 limits', b'## 1.5.1 limits'))
    if name != 'SDK':
        return
    files['ccp/README.md'] = files['ccp/README.md'].replace(b'](CCP.md)', b'](../CCP.md)')
    files['drivers/README.md'] = ("""# Banked 1.5.1 driver sources

This SDK contains the driver assembly sources, the leaf package helper and a sample service client. The service and registration offsets belong to the selected system map. Use the ready-made system and provider pair in the matching platform kit for normal use. See [DRIVERS.md](../DRIVERS.md).

## Assemble matching driver-aware profiles from source

Check out the commit in SOURCE.txt. From the repository root, use Bash, Python 3, the qualified Z80 assembler (`z80asm`) and cpmtools (`cpmcp`, `cpmls`, `cpmrm`, `cpmchattr`) on PATH, and the extracted, digest-checked Banked 1.0.3 build input kit (with `disks/800` and `source/demo/abi2/8000`). The SDK alone is not a complete build environment.

```sh
bash tools/ccp15/build.sh "$KIT" "$OUT"
```

Use an absolute path to the input kit and a new absolute output directory outside the checkout. This stages the matching profiles, builds the driver code through `tools/build_banked_drivers.py` and `tools/banked_driver_media.py`, then composes matching 1.5.1 system/provider images under `$OUT/composed`. Driver fragments require the generated addresses of their own profile. Do not boot or mix intermediate staged images. See the [1.5.1 build and requalification instructions]({banked}blob/{revision}/docs/engineering/2026-12-31-ccp151-assurance.md).

`packaging/banked-1.5.1/pack.py` is a separate release assembly step, not a driver assembler. It requires the six digest-verified 1.4.1 distribution templates, the matching 1.5.1 composition and the stock RomWBW ROM. It packages the matched media and documentation; firmware is not included in this SDK.
""").format(banked=banked,revision=revision).encode()
    key = 'MMS-Q10-INTERFACE.md'
    doc = files[key].decode()
    doc = doc.replace('](../src/banked/mms/README.md)', f']({banked}blob/{revision}/src/banked/mms/README.md)')
    doc = doc.replace('](../docs/programmers/MMS.md)', '](MMS.md)')
    doc = doc.replace('](MMS-Q6-ACCESS.md)', f']({banked}blob/{MMS_REVIEW_REV}/specifications/MMS-Q6-ACCESS.md)')
    doc = doc.replace('[decision queue](../docs/engineering/decisions/pending/)',
                      f'[consolidated decision register]({family}tree/{FAMILY_REV}/docs/engineering/decisions/accepted)')
    doc = re.sub(r'\]\(\.\./tools/studies/(mms[a-z0-9]+)\)',
                 lambda m: f']({banked}tree/{MMS_REVIEW_REV}/tools/studies/{m.group(1)})', doc)
    for slug, edr in MMS_DECISIONS.items():
        old = f'](../docs/engineering/decisions/pending/{slug}.md)'
        assert doc.count(old) == 1, slug
        doc = doc.replace(old, f']({family}blob/{FAMILY_REV}/docs/engineering/decisions/accepted/{edr}.md)')
    files[key] = doc.encode()


def package(templates, composed, firmware, dest, revision):
    if not __debug__: raise SystemExit('Assertions required')
    assert re.fullmatch(r'[0-9a-f]{40}',revision)
    assert sha((templates/'SHA256SUMS').read_bytes()) == PREVIOUS_MANIFEST
    old_checks = dict((name,h) for h,name in (line.split('  ') for line in (templates/'SHA256SUMS').read_text().splitlines()))
    assert set(old_checks) == {f'BetterCPM-Banked-1.4.1-{name}.zip' for name in TYPES}
    for name,h in old_checks.items(): assert sha((templates/name).read_bytes())==h,name
    qualified = json.loads((ROOT/'docs/engineering/evidence/2026-12-31-ccp151/images.json').read_text())
    qualified = {n:h for n,h in qualified.items() if n.endswith('.img')}
    assert len(qualified)==20
    assert {str(p.relative_to(composed)) for p in composed.rglob('*.img')} == set(qualified)
    for name,h in qualified.items(): assert sha((composed/name).read_bytes())==h,name
    notes = (ROOT/'docs/releases/BANKED-1.5.1.md').read_bytes()
    op = (ROOT/'docs/user/CCP-15-TRIAL.md').read_text().replace('../programmers/Banked-15-CCP.md','CCP-PROGRAMMING.md')
    guide = (ROOT/'docs/programmers/Banked-15-CCP.md').read_text().replace('../user/CCP-15-TRIAL.md','CCP.md').replace('../../tools/','https://github.com/CPMArchives/BetterCPM-Banked/blob/'+revision+'/tools/')
    drv = (ROOT/'packaging/banked-1.4/DRIVERS.md').read_text().replace('Banked 1.4 ·','Banked 1.5.1 ·').replace('The ordinary factory 63K system and the optional 63-basic driver system differ in MMS support.', 'The ordinary factory 63K system and optional 63-basic system differ in MMS support. The 63-plain provider profile has ordinary 63K without MMS.').replace('The cpmsim kit includes all three. The RomWBW kits include 62-basic plus 63-basic in the ordinary editions or 63-tcap in the MMS editions.', 'All platform kits include the four matched 1.5.1 profiles (62-basic, 63-plain, 63-basic, 63-tcap). Choose the correct profile and keep its media together.').replace('The packaged system maps describe these individual images, not the factory dual-boot layout.', 'The image-provenance manifest describes the individually qualified profile inputs and the version-only change. The factory dual selector is separate.')
    common = {'RELEASE.md':notes,'CCP.md':op.encode(),'CCP-PROGRAMMING.md':guide.encode(),'DRIVERS.md':drv.encode(),'SOURCE.txt':f'BetterCP/M Banked 1.5.1\nhttps://github.com/CPMArchives/BetterCPM-Banked/commit/{revision}\n1.5 baseline: {BASELINE}\n'.encode()}
    dest.mkdir()
    with TemporaryDirectory() as temp:
        w = Path(temp)
        stamped = w/'stamped'
        provenance = {}
        for name in sorted(qualified): provenance[name] = stamp(composed/name,stamped/name)
        def profile(machine):
            files={}
            for mode,k,label in (('base',62,'62-basic'),('plain',63,'63-plain'),('base',63,'63-basic'),('tc',63,'63-tcap')):
                source=stamped/mode/f'{machine}-{k}'
                folder=f'drivers/{label}/'
                for img in sorted(source.glob('*.img')):
                    path = folder+('' if img.name=='complete.img' else 'providers/')+img.name
                    data=img.read_bytes(); files[path]=data
                    if machine=='romwbw' and img.name!='complete.img': files[path[:-4]+'.ide']=ide_header(data)+data
                # Preserve the separate provider files from the matching, verified
                # guest image rather than copying binaries from an older kit.
                names = [('drivers.img','DVR.COM'), ('drivers.img','PORT.RSX')] if machine=='cpmsim' else [('drivers.img','DVR.COM'), ('drivers.img','CTCH.RSX'), ('drivers.img','TIME.RSX'), ('sio.img','SIOB.RSX')]
                if machine=='cpmsim' and k==63: names.append(('drivers.img','TIME.RSX'))
                with TemporaryDirectory() as t:
                    local=Path(t); (local/'diskdefs').write_text(DISKDEFS)
                    for origin,stem in names:
                        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(source/origin),'0:'+stem,stem],cwd=local,check=True)
                        files[folder+'providers/'+stem.lower()] = (local/stem).read_bytes()
            return files
        # Prepare the two existing standalone/slice layouts from matched low/high
        # ROMWBW complete images. Never generate a staged, uncomposed image.
        romsets={}
        for suffix,mode in (('','plain'),('-MMS','tc')):
            standalone=templates/f'BetterCPM-Banked-1.4.1-Standalone{suffix}.zip'
            old=read_zip(standalone,standalone.stem+'/')['Banked-Boot.img']
            assert len(old)==16*SIZE
            first=pair(stamped,mode,firmware.read_bytes())
            out=w/('ordinary' if not suffix else 'mms');out.mkdir()
            # The paired test is a single volume; the published standalone
            # format uses the existing 16-slice reader count (build_banked_usb.py).
            assert first[4096+30] == 1 and old[4096+30] == 16
            first = bytearray(first); first[4096+30] = 16
            boot=bytes(first)+old[SIZE:]
            (out/'Banked-Boot.img').write_bytes(boot)
            export(out)
            slices=read_zip(out/'BetterCPM-Banked-Slice-Preview.zip')
            budget={'low_profile':'base/romwbw-62/complete.img','high_profile':f'{mode}/romwbw-63/complete.img','low_tpa':62*1024,'high_tpa':63*1024,'resident_mms_high':506 if suffix else 0,'bank0_recovered':1967,'bank0_remaining':961,'largest_span':553,'slice_loader':json.loads((out/'loader-budget.json').read_text())}
            romsets[suffix]=(boot,slices,json.dumps(budget,indent=2).encode()+b'\n')
        for name in TYPES:
            path=templates/f'BetterCPM-Banked-1.4.1-{name}.zip'
            files=read_zip(path,path.stem+'/')
            # The old driver binaries and maps are not matching 1.5.1 media.
            files={n:v for n,v in files.items() if not n.startswith('drivers/') or name=='SDK'}
            files.update(common)
            if name=='SDK':
                files.pop('ccp/mini.mac',None)
                files['ccp/README.md']=guide.encode()
            else:
                machine='cpmsim' if name=='cpmsim' else 'romwbw'
                files.update(profile(machine))
                files['image-provenance.json']=(json.dumps({n:v for n,v in provenance.items() if machine in n},indent=2)+'\n').encode()
                if machine=='cpmsim':
                    for label,mode,k in (('62','base',62),('63','plain',63),('mms','tc',63)):
                        files[f'factory/{label}/drivea.dsk']=(stamped/mode/f'cpmsim-{k}'/'complete.img').read_bytes()
                else:
                    suffix='-MMS' if name.endswith('-MMS') else ''
                    boot,slices,budget=romsets[suffix]
                    files['memory-budget.json']=budget
                    if name.startswith('Standalone'):
                        files['Banked-Boot.img']=boot
                    else:
                        for n,data in slices.items():
                            if n not in ('README.txt','SHA256SUMS'): files[n]=data
            correct_docs(files,name,revision)
            archive(dest,name,files,'1.5.1')
        (dest/'SHA256SUMS').write_bytes(manifest({p.name:p.read_bytes() for p in dest.glob('*.zip')}))

if __name__=='__main__':
    package(*(Path(s).resolve() for s in sys.argv[1:5]),sys.argv[5])
