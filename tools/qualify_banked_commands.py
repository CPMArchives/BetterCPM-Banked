"""Build and exercise both replaceable cpmsim CCPs from a checkout or reference export."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import build_banked_commands as commands
from build_banked_romwbw import bootstrap
from check_banked_calls import ROOT, assemble, check
from check_banked_console import DATA, maximum_com
import check_banked_console_path as paths
import check_banked_console_random as random_io
import check_banked_console_startup as startup
import check_banked_console_xsub as xsub
from check_banked_files import equates


def fixtures(work, assembler):
    """Supply only the Stage 5D clients. The current seed contains just BIG.COM."""
    profile = bootstrap(work, assembler)/'source/profile'
    args = argparse.Namespace(assembler=assembler)
    clients = paths.build_programs(work, args, json.loads((paths.named.DATA/'results.json').read_text()))

    def com(name, source, prefix=''):
        return assemble(work, assembler, name, prefix+source.read_text(), 0x100)[0]

    big = maximum_com(work, assembler)
    files = {'0:BIG.COM': big, '0:XL.COM': big+bytes(128),
             '0:HELLO.COM': com('hello', DATA/'hello.mac'),
             '0:ASK.COM': com('ask', xsub.DATA/'ask.mac'),
             '0:XSUB.COM': (profile/'build/utilities/XSUB.COM').read_bytes(),
             '0:NDR.COM': clients['ndr'], '0:PATH.COM': clients['path'],
             '0:RANDOM.COM': random_io.client(work, args, 'random', 0, True),
             '0:WORK.NDR': startup.sets.WORK}
    for area in (1, 2):
        files[f'{area}:WHO.COM'] = com(f'who{area}', paths.DATA/'who.mac', equates(AREA=area))
    shutil.copyfile(ROOT/'sdk/banked/diskdefs', work/'diskdefs')
    disk = work/'clients.dsk'
    disk.write_bytes(b'\xe5'*(360*1024))
    for name, data in files.items():
        (work/'seed').write_bytes(data)
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'banked', disk, 'seed', name], cwd=work, check=True)
    # The public clients are identical on each layout. BIG checks both split points.
    demo = work/'demo'
    for abi in ('abi1', 'abi2'):
        for split in ('8000', 'C000'):
            dest = demo/abi/split
            dest.mkdir(parents=True)
            shutil.copyfile(disk, dest/'driveb.dsk')
    return profile, demo


def round_trip(folder, work):
    """Use the public CLI as well as the in-process installer in the emulator tests."""
    cli = [sys.executable, '-B', ROOT/'tools/build_banked_commands.py']
    for abi in ('abi1', 'abi2'):
        for split in ('8000', 'C000'):
            with TemporaryDirectory(dir=work) as tmp:
                root = Path(tmp)
                disk = folder/'default'/abi/split/'drivea.dsk'
                for shell in ('mini', 'default'):
                    reference = folder/shell/abi/split/'drivea.dsk'
                    package = root/(shell+'.ccp')
                    output = root/(shell+'.dsk')
                    subprocess.run([*cli, 'extract', reference, package], check=True)
                    subprocess.run([*cli, 'install', disk, package, output], check=True)
                    check(output.read_bytes() == reference.read_bytes(),
                          f'{folder.name}/{abi}/{split}: {shell} CLI replacement differs')
                    disk = output


def qualify(work, args):
    if args.profile:
        profile, demo = args.profile.resolve(), args.demo.resolve()
    else:
        profile, demo = fixtures(work, args.assembler)
    images = work/'images'
    for monitor in ('basic', 'ansi'):
        for shell in ('default', 'mini'):
            commands.build(profile, args.assembler, images/monitor/shell, demo, monitor, shell == 'mini')
        round_trip(images/monitor, work)
    subprocess.run([sys.executable, '-B', ROOT/'tools/check_banked_commands.py', profile,
                    '--images', images, '--simulator', args.simulator.resolve(),
                    '--assembler', args.assembler], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulator', type=Path, required=True)
    parser.add_argument('--profile', type=Path)
    parser.add_argument('--demo', type=Path)
    args = parser.parse_args()
    if bool(args.profile) != bool(args.demo):
        parser.error('supply the checked profile and demo export together')
    for tool in ('z80asm', 'cpmcp', 'cpmrm'):
        check(shutil.which(tool), f'{tool} required')
    args.assembler = Path(shutil.which('z80asm')).resolve()
    with TemporaryDirectory() as tmp:
        qualify(Path(tmp), args)
