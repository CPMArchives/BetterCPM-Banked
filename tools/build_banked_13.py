"""Build matching Banked 1.3 profiles in a fresh private directory."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from banked_associations import stage, verify_media
from build_banked_shells import package


def build(kit, output, rom):
    if not __debug__:
        raise RuntimeError('Enable build assertions')
    output.mkdir()
    with TemporaryDirectory() as tmp:
        tree = stage(Path(tmp))
        def run(name, *args):
            subprocess.run([sys.executable, '-B', tree/'tools'/name, kit, *args],
                           env=dict(os.environ, BCPM_SHELLS='1'), check=True)

        low = output/'62.dsk'
        run('build_banked_linear.py', low)
        for variant in ('enabled', 'plain'):
            dest = output/variant
            if variant == 'enabled':
                run('build_banked_tcap.py', dest, '--rom', rom, '--shells')
            else:
                run('build_banked_tpa.py', dest, '--linear', '--rom', rom)
            (dest/'62/disks').mkdir(parents=True)
            (dest/'62/disks/drivea.dsk').write_bytes(low.read_bytes())
            package(dest, [dest/'62/disks/drivea.dsk', dest/'disks/drivea.dsk', dest/'Banked-Boot.img'])
            verify_media(dest, True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('kit', 'output', 'rom'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    build(args.kit.resolve(), args.output.resolve(), args.rom.resolve())
