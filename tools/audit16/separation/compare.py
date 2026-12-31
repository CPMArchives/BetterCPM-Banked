"""Compare full images and placement metadata for the source-only separation.

No emulator is started. Equality with a maintenance candidate does not qualify
that candidate's behavior or constitute independent assessment.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from check_console_owners import validate

RELEASE = '6398a999e5fade09dd5a44f167126935dc84f333'
MAINTENANCE = 'ccb716f091a49939e871e58a37418431409f913a'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text())


def profile(build, key):
    mode, name = key.split('/')
    directory = build / 'profiles' / (mode + '-out') / name
    return directory, load(directory / 'new.json')


def line_buffer(build, key, meta, address):
    image = (build / 'composed' / key / 'drivers.img').read_bytes()
    component = meta['components']['console']
    start = 32768 + component['offset']
    code = image[start:start + component['size']]
    require(code[24] == 0xc3, key + ': Function 10 vector changed')
    offset = int.from_bytes(code[25:27], 'little') - 0x4c00
    require(0 <= offset < len(code), key + ': input target out of component')
    first = code[offset:offset + 48]
    require(b'\x32' + address.to_bytes(2, 'little') in first,
            key + ': wrong compiled input-buffer store')
    require(b'\x11' + address.to_bytes(2, 'little') + b'\x0e\x0a' in first,
            key + ': wrong compiled input-buffer service argument')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release_separated', type=Path)
    parser.add_argument('maintenance_control', type=Path)
    parser.add_argument('maintenance_separated', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    manifest = load(ROOT / 'docs/engineering/evidence/2026-12-30-ccp15-correction/images.json')
    expected = {key: digest for key, digest in manifest.items() if key.endswith('.img')}
    maps = load(ROOT / 'docs/engineering/evidence/ccp16-audit/maps.json')
    require(len(maps) == 8 and len(expected) == 20, 'Reference coverage changed')
    images = {}
    for key, digest in sorted(expected.items()):
        release = (args.release_separated / 'composed' / key).read_bytes()
        control = (args.maintenance_control / 'composed' / key).read_bytes()
        trial = (args.maintenance_separated / 'composed' / key).read_bytes()
        require(hashlib.sha256(release).hexdigest() == digest, key + ': release image changed')
        require(control == trial, key + ': maintenance image changed after separation')
        require(control != release, key + ': maintenance comparison accidentally used release control')
        images[key] = dict(release=digest, maintenance=hashlib.sha256(control).hexdigest(),
                           release_equal=True, maintenance_equal=True)
    profiles = {}
    for key, ref in sorted(maps.items()):
        release_dir, release = profile(args.release_separated, key)
        _, control = profile(args.maintenance_control, key)
        maintenance_dir, trial = profile(args.maintenance_separated, key)
        require(release['components'] == ref['component_manifest'], key + ': component placement changed')
        require(release['memory'] == ref['ram'], key + ': physical memory ledger changed')
        for field in ('components', 'memory', 'rsx', 'session', 'shell', 'split', 'common', 'entry_guard'):
            require(control[field] == trial[field], key + ': maintenance metadata changed: ' + field)
        for name, meta in [('release', release), ('maintenance', trial)]:
            require(meta['rsx']['slots'] == 7, key + ': admission count changed')
            tpa = meta['common'] - 0x100
            require(tpa == int(key[-2:]) * 1024, key + ': TPA boundary changed')
            mms = meta['components'].get('mms-fixed')
            require(mms is None or mms['size'] <= 512, key + ': fixed MMS grew')
        for directory in (release_dir, maintenance_dir):
            validate(directory / 'tree/src/banked')
        line_buffer(args.release_separated, key, release, 0x1cff)
        line_buffer(args.maintenance_control, key, control, 0x245c)
        line_buffer(args.maintenance_separated, key, trial, 0x245c)
        # All existing published symbol addresses remain; new EQU aliases may
        # appear in a consumer's listing without occupying storage.
        for component, symbols in control['symbols'].items():
            for symbol, value in symbols.items():
                require(trial['symbols'][component].get(symbol) == value,
                        key + ': moved existing symbol ' + component + '/' + symbol)
        profiles[key] = dict(tpa_bytes=trial['common'] - 256, rsx_slots=7,
                             fixed_mms_bytes=trial['components'].get('mms-fixed', {}).get('size', 0),
                             console_bytes=trial['components']['console']['size'],
                             console_capacity=trial['components']['console']['capacity'],
                             placement_equal=True, existing_symbols_equal=True,
                             compiled_release_input='1CFFh', compiled_maintenance_input='245Ch')
    result = dict(release_control=RELEASE, maintenance_candidate=MAINTENANCE,
                  kind='developer build comparison; no fresh guest execution',
                  release_images_equal=20, maintenance_images_equal=20,
                  profiles=profiles, images=images,
                  owners=validate(ROOT / 'src/banked'))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'comparison.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print('20/20 release images and 20/20 maintenance-candidate images unchanged.')
    print('Eight paired placement/symbol/budget checks and 16 staged owner checks passed.')
    print('Compiled input buffers distinguish release (1CFFh) from maintenance (245Ch).')


if __name__ == '__main__':
    main()
