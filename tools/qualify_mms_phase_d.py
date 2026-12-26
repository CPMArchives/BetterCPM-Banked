"""Rebuild the 63 KiB profiles and repeat Phase D plus fallback on Phase E on disposable emulator disks."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent
CP = ('cp', 'clean', 'limited', 'coldboot', 'nostart', 'extensions')
RC = ('mms', 'rc', 'mmsclean', 'mmscoldboot', 'mmsnostart', 'mmsguard',
      'mmsearly', 'mmsmarked', 'mmsloaded', 'mmsretired', 'mmsopen', 'mmsw',
      'mmsc', 'mmsfiles', 'mmsreplay', 'trial', 'warm', 'cold', 'release', 'xentry', 'hold', 'mmsextensions', 'fallback')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('kit', 'cpmsim', 'rc2014', 'rom', 'logs'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--jobs', type=int, default=3)
    args = parser.parse_args()
    if not __debug__ or args.jobs < 1:
        parser.error('Require assertions and at least one worker')
    logs = args.logs.resolve()
    logs.mkdir(parents=True, exist_ok=False)
    rom = args.rom.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        media = Path(tmp)/'build'
        inputs = [args.kit.resolve(), media, '--mms', '--linear', '--rom', rom]
        with (logs/'build.log').open('wb') as out:
            subprocess.run([sys.executable, TOOLS/'build_banked_tpa.py', *inputs],
                           check=True, stdout=out, stderr=subprocess.STDOUT)
        drive = media/'disks/drivea.dsk'
        ide = media/'Banked-USB.ide'
        hashes = {p: sha256(p.read_bytes()).hexdigest() for p in (drive, ide, rom)}
        def run(case):
            argv = (['cp', args.cpmsim.resolve(), drive] if case in CP else
                    ['rc', args.rc2014.resolve(), ide, rom])
            if case not in ('cp', 'rc'):
                argv.append(case)
            with (logs/(case+'.out')).open('wb') as out:
                result = subprocess.run([sys.executable, TOOLS/'test_mms_integration.py', *argv],
                                        cwd=logs, stdout=out, stderr=subprocess.STDOUT)
            passed = result.returncode == 0 and (logs/f'integration-{case}.log').stat().st_size > 0
            print(case, 'PASS' if passed else 'FAIL', flush=True)
            return passed

        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(run, CP+RC))
        assert all(sha256(p.read_bytes()).hexdigest()==h for p,h in hashes.items())
        summary = [f'{h}  {p.name}' for p,h in hashes.items()]
        summary += [case+(' PASS' if ok else ' FAIL') for case,ok in zip(CP+RC,results)]
        (logs/'summary.txt').write_text('\n'.join(summary)+'\n')
        if not all(results):
            raise SystemExit('One or more scenarios failed. Inspect the case logs.')


if __name__ == '__main__':
    main()
