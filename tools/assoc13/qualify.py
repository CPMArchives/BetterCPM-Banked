"""Rebuild controls, test the association profile, and verify private media."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from banked_associations import stage

DRI = '58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c'


def run(work, script, *args, log):
    with (work/log).open('wb') as stream:
        subprocess.run([sys.executable, '-B', script, *args], cwd=work,
                       env=dict(os.environ, BCPM_SHELLS='1'), stdout=stream,
                       stderr=subprocess.STDOUT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('dri', type=Path)
    parser.add_argument('work', type=Path)
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--tcap', action='store_true',
                        help='link the 1.3 display implementation into 63K test images')
    args = parser.parse_args()
    if not __debug__ or hashlib.sha256(args.dri.read_bytes()).hexdigest()!=DRI:
        parser.error('enable assertions and supply the unmodified DRI SUBMIT.COM')
    if not args.build_only and not os.environ.get('ECP_PLATFORM'):
        parser.error('ECP_PLATFORM must point to the simulator fixtures')
    work = args.work.resolve()
    control = work/'control'
    work.mkdir()
    control.mkdir()
    if args.tcap:
        initial = stage(work/'associations')
        subprocess.run([sys.executable, '-B', '-c',
                        'from build_banked_tcap import prepare; from pathlib import Path; '
                        'import sys; prepare(Path(sys.argv[1]))', work/'source'],
                       cwd=initial/'tools', check=True)
    else:
        stage(work/'source')
    for folder in ('src','tools','metadata','sdk/banked','third_party/ted',
                   'third_party/z80pack/patches','profiles/tpa63','docs/user','specifications'):
        shutil.copytree(ROOT/folder, control/'source'/folder, symlinks=True)
    shutil.copyfile(args.dri,work/'dri.com')
    shutil.copyfile(ROOT/'sdk/banked/shell/shell.inc',work/'shell.inc')
    for dest in (control,work):
        shutil.copytree(args.kit, dest/'inputs')
        for filename in [*HERE.glob('*.py'),*HERE.glob('*.mac')]:
            shutil.copyfile(filename,dest/filename.name)
    for platform in ('cpmsim','romwbw'):
        for k in ('62','63'):
            name=platform+k
            print('Building',name,flush=True)
            for dest in (control, work):
                run(dest,'build.py',platform,k,log=name+'.build')
            if args.build_only:
                continue
            run(work,'cases.py',platform,k,log=name+'.final')
            for fault in (('3A',) if platform=='romwbw' else ('1A','1R','2A','2R','3A','3R')):
                run(work,'cases.py',platform,k,fault,log=name+fault+'.final')
            if platform=='cpmsim':
                for case in ('cold','menu'):
                    run(work,case+'.py',k,log=case+k+'.log')
    if not args.build_only:
        run(work,'verify.py',work,work/'evidence',log='verified.log')


if __name__ == '__main__':
    main()
