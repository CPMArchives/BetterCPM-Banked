"""Build optional nested-shell evaluation media and the example SDK."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from romwbw_media import DISKDEFS, SIZE

ROOT = Path(__file__).resolve().parents[1]
SDK = ROOT/'sdk/banked/shell'
NAMES = ('shell.rsx', 'menu.com', 'files.com', 'wake.com', 'shclear.com', 'menu.cfg')


def read_back(image, directory):
    with image.open('rb') as stream:
        (directory/'boot.img').write_bytes(stream.read(SIZE))
    (directory/'diskdefs').write_text(DISKDEFS)
    for name in NAMES:
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', 'boot.img',
                        '0:'+name, name], cwd=directory, check=True)
    return {name: (directory/name).read_bytes() for name in NAMES}


def package(output, images):
    sdk = output/'Shell-SDK.zip'
    reference = None
    for image in images:
        with TemporaryDirectory() as tmp:
            contents = read_back(image, Path(tmp))
        if reference is not None and contents != reference:
            raise ValueError('shell commands disagree across layouts')
        reference = contents
    if len(reference['shell.rsx']) != 512 or any(not data for data in reference.values()):
        raise ValueError('invalid shell media')
    with ZipFile(sdk, 'x', ZIP_DEFLATED) as bundle:
        for filename, data in reference.items():
            bundle.writestr('bin/'+filename.upper(), data)
        for source in sorted(SDK.iterdir()):
            if source.suffix in {'.inc', '.mac', '.md'}:
                bundle.write(source, source.name)
        for name in ('SHELLS.md', 'SHELLS.svg', 'SHELLS.mmd', 'MMS.md'):
            bundle.write(ROOT/'docs/user'/name, name)
        bundle.write(ROOT/'src/banked/shell/service.mac', 'service.mac')
        bundle.write(ROOT/'sdk/banked/leaf.py', 'leaf.py')
    with (output/'Shell-SHA256SUMS').open('x') as manifest:
        for path in [*images, sdk]:
            print(sha256(path.read_bytes()).hexdigest(), '  ', path.relative_to(output),
                  sep='', file=manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rom', type=Path, help='also build dual RomWBW media')
    parser.add_argument('--associations', action='store_true',
                        help='include CONFIG /ASSOC and the shared transient resolver')
    args = parser.parse_args()
    if args.associations:
        from banked_associations import stage, verify_media
        with TemporaryDirectory() as tmp:
            source = stage(Path(tmp))
            cmd = [sys.executable, '-B', source/'tools/build_banked_shells.py',
                   args.kit.resolve(), args.output.resolve()]
            if args.rom:
                cmd.extend(['--rom', args.rom.resolve()])
            subprocess.run(cmd, check=True)
        verify_media(args.output.resolve(), bool(args.rom))
        return
    if not __debug__:
        parser.error('build verification requires Python assertions')
    root = args.output.resolve()
    root.mkdir(parents=True)
    kit = args.kit.resolve()
    env = dict(os.environ, BCPM_SHELLS='1')
    low = root/'62/disks/drivea.dsk'
    images = [low, root/'disks/drivea.dsk']
    command = [sys.executable, '-B', ROOT/'tools/build_banked_tpa.py', kit,
               root, '--linear', '--mms']
    if args.rom:
        command.extend(['--rom', args.rom.resolve()])
        images.append(root/'Banked-Boot.img')
    subprocess.run([sys.executable, '-B', ROOT/'tools/build_banked_linear.py',
                    kit, low], check=True, env=env)
    subprocess.run(command, check=True, env=env)
    package(root, images)


if __name__ == '__main__':
    main()
