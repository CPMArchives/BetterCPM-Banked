"""Build the dual-TPA RomWBW distribution from a Banked checkout."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from build_banked_tpa import ROOT, build_romwbw
from build_distribution import prepare_profile, source_identity
from build_profiles import context_environment, select_profile
from check_banked_console import maximum_com


def bootstrap(work, assembler):
    """Rebuild the shared kernel's checked profile and 62 KiB edge probe."""
    profile = select_profile('cpmsim-fullram', 'z80pack')
    identity = source_identity(profile, assembler=assembler)
    tree = prepare_profile(work, 'z80pack', identity, profile)
    env = context_environment(tree/'build/profile/context.json', tree/'src/system/layout.inc')
    env['BETTERCPM_ASSEMBLER'] = str(assembler)
    for args in (['-c', 'from pathlib import Path; import sys, build_pds_worker; '
                  'build_pds_worker.build(Path(sys.argv[1]))', assembler],
                 ['build_checked_carriers.py', '--assembler', assembler]):
        subprocess.run([sys.executable, '-B', *args], cwd=tree/'tools', env=env, check=True)

    inputs = work/'inputs'
    (inputs/'source/profile').mkdir(parents=True)
    (tree/'build').rename(inputs/'source/profile/build')
    demo = inputs/'source/demo/abi2/8000'
    demo.mkdir(parents=True)
    shutil.copyfile(ROOT/'sdk/banked/diskdefs', demo/'diskdefs')
    (demo/'driveb.dsk').write_bytes(b'\xe5'*(360*1024))
    (demo/'big.com').write_bytes(maximum_com(demo, assembler))
    subprocess.run(['cpmcp', '-T', 'raw', '-f', 'banked', 'driveb.dsk',
                    'big.com', '0:BIG.COM'], cwd=demo, check=True)

    # Reuse the tracked, hash-checked utility collection. The HBIOS builder
    # replaces the system tracks and all RomWBW-specific programs.
    disk = inputs/'disks/800'
    disk.mkdir(parents=True)
    shutil.copyfile(ROOT/'website/live/drivea-1.0.3.dsk', disk/'drivea.dsk')
    from build_banked import disk_definition
    from build_banked_floppies import geometry
    volume = dict(name='ROOT', area='A0:', off=12, files=['FDB.COM'])
    layout = dict(kib=800, tracks=160, block=2048, entries=128,
                  path='PATH A0:', disks=[volume])
    (disk/'diskdefs').write_text(disk_definition(geometry(layout,volume),'a'))
    (disk.parent/'layout.json').write_text(json.dumps([layout]))
    return inputs


def main():
    missing = [cmd for cmd in ('git','z80asm','cpmcp','cpmrm') if not shutil.which(cmd)]
    if missing:
        raise SystemExit('Missing build tools on PATH: '+', '.join(missing))
    dest = ROOT/'build/romwbw'
    dest.parent.mkdir(exist_ok=True)
    with TemporaryDirectory() as folder, TemporaryDirectory(dir=dest.parent) as staging:
        work = Path(folder)
        inputs = bootstrap(work, Path(shutil.which('z80asm')).resolve())
        output = Path(staging)
        build_romwbw(work, inputs, output)
        for item in output.rglob('*'):
            if item.is_file():
                target = dest/item.relative_to(output)
                target.parent.mkdir(exist_ok=True, parents=True)
                item.replace(target)
    print('RomWBW dual-TPA images and native installers built in',dest)


if __name__ == '__main__':
    main()
