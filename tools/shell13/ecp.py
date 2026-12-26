"""Build an isolated compatibility fixture. Never patch the checkout."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
fixture = root/'docs/engineering/evidence/2026-12-26-ecp-loader-gap'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('kit', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--rom', type=Path)
args = parser.parse_args()
with TemporaryDirectory() as tmp:
    stage = Path(tmp)
    for folder in ('tools', 'src', 'metadata', 'sdk/banked', 'profiles/tpa63',
                   'third_party/ted', 'third_party/z80pack/patches', 'docs/user', 'specifications'):
        shutil.copytree(root/folder, stage/folder, symlinks=True)
    for path in fixture.glob('ecp-test-*.mac'):
        shutil.copyfile(path, stage/'src/banked'/path.name)
    subprocess.run([sys.executable, fixture/'patch.py'], cwd=stage, check=True)
    # The fixture replaces two tail instructions with a three-byte CALL.
    # Shrink a branch over one JP to keep the MMS cold guard at 3CF8h.
    variables = stage/'src/ccp/var.inc'
    src = variables.read_text()
    if src.count('JP C,VR_NBOUND') != 1:
        raise ValueError('variable validator moved')
    variables.write_text(src.replace('JP C,VR_NBOUND', 'JR C,VR_NBOUND'))
    env = dict(os.environ, BCPM_SHELLS='1')
    command = [sys.executable, '-B', stage/'tools/build_banked_tpa.py',
               args.kit.resolve(), args.output.resolve(), '--linear', '--mms']
    if args.rom:
        command.extend(['--rom', args.rom.resolve()])
    subprocess.run(command, env=env, check=True)
    subprocess.run([sys.executable, '-B', stage/'tools/build_banked_linear.py',
                    args.kit.resolve(), args.output.resolve()/'62/disks/drivea.dsk'],
                   env=env, check=True)
