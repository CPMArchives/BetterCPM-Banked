"""Record the sources and staged ordering used by the execution/return study.

This is a static evidence collector, not an emulator or product qualification.
Run from any directory; output is deterministic for the pinned source revision.
"""
import argparse
import csv
import hashlib
import importlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
RELEASE = '6398a999e5fade09dd5a44f167126935dc84f333'
BASE = '90c1d1b857417790bfaaf1d4990ba46bed63d595'
DEFAULT = ROOT / 'docs/engineering/evidence/ccp16-execution-return'

# Exact, unique beginning and exclusive end anchors. These are reviewed
# observations, not a complete call graph or an inferred residency proof.
SPANS = [
    ('gateway-entry', 'src/banked/gates.mac', 'ENTER0:', '; The two bank 0 callers', 'platform', 'Save application context before ordinary service work'),
    ('gateway-copy', 'src/banked/gates.mac', 'GET:', 'ABORT:', 'platform', 'Bound transfers and restrict call state'),
    ('gateway-warm', 'src/banked/gates.mac', 'WARM:', 'TOZERO:', 'platform', 'Establish exchange stack and Bank 0 before warm dispatch'),
    ('loader', 'src/banked/launch.mac', 'LOAD:', 'COPYREC:', 'execution', 'Size preflight and per-record destination limit'),
    ('loader-finish', 'src/banked/launch.mac', 'LOADED:', 'NEXTREC:', 'execution', 'Check loaded extent and close before restoration and readback'),
    ('application-handoff', 'src/banked/launch.mac', 'COMTRANSFER:', 'SEND:', 'execution/platform', 'Vectors arguments and application stack'),
    ('warm-iobyte', 'src/banked/launch.mac', 'RESUME:', '; CL_NEXT owns', 'recovery', 'Reconcile checked application route before command return'),
    ('console-startup', 'src/banked/console.mac', 'STARTCCP:', 'BANNER:', 'session/CCP', 'Compose command environment and enter shell'),
    ('console-return', 'src/banked/console.mac', 'CANCEL:', '; Use the trial', 'recovery/session', 'Guards cancellation PDS warm and shell entry share one source'),
    ('application-print', 'src/banked/console.mac', 'USERPRINT:', '; Use the source stream', 'application-console', 'Bound foreign reads before character output'),
    ('load-source-check', 'src/banked/console.mac', 'CHECKSUM:', 'REFUSED:', 'execution', 'Source-stream integrity belongs to execution'),
    ('load-error-rendering', 'src/banked/console.mac', 'REFUSED:', '; Function 10.', 'CCP', 'Private command message references in loader rejection path'),
    ('application-line', 'src/banked/console.mac', 'LINEBUF EQU', 'LOCALLOOK:', 'application-console', 'Own edit workspace for the complete public call'),
    ('destination-readback', 'src/banked/system.mac', 'SWEEPCOM:', 'OVERSIZE:', 'execution', 'Read destination after final write before entry'),
    ('prototype-return', 'src/banked/system.mac', 'RESTART:', 'FRESH:', 'recovery', 'Historical source is transformed by the module builder'),
    ('association-stub', 'src/banked/astub.mac', 'LEAVE:', 'ENTER:', 'session-association', 'Retain active restoration ownership across the callback'),
    ('association-restoration', 'src/banked/assoc.mac', 'LEAVE:', 'DRIVE:', 'session-association', 'Queue publication and saved location restoration'),
    ('association-file-hook', 'src/banked/assoc.mac', 'PIN:', 'SETNAME:', 'session-association', 'File interceptor can remain live during application execution'),
    ('batch-exit', 'src/banked/batchinput.mac', 'XS_ZERO:', '; USERLINE has checked', 'input', 'Explicit Function 0 has its own relinquishment semantics'),
    ('ecp-resume', 'src/banked/ecp-core.mac', 'RESUME:', 'EFILENAME:', 'session-source', 'Consume or reject pending resolver result before input'),
    ('ecp-accounting', 'src/banked/ecp-context.mac', 'PENDING:', '; The previous submission', 'session-source', 'Editor pending and shell source acquisition differ'),
    ('shell-claim', 'src/banked/shell/service.mac', 'CLAIM:', 'PUSHX:', 'shell-service', 'Bound depth and monotonically issued sequence claim'),
    ('shell-launch-identity', 'src/banked/shell/overlay.mac', 'LAUNCH:', 'REQUEST:', 'shell-service', 'Record resolved file drive user and basename'),
    ('resident-relink', 'src/banked/rsx-dispatch.inc', 'RELINK:', 'ROUTEX:', 'resident-registry', 'Revoke old grants and publish copied directory head'),
    ('recovery-independent', 'src/banked/recovery-return.mac', 'RESTORE:', '        END', 'recovery', 'Close dispatch before independent known recovery route'),
    ('recovery-shadow', 'src/banked/recovery-warm.mac', 'RESTORE:', '        END', 'recovery', 'Use a fresh stack and checked retained boot state'),
    ('cpx-pending', 'tools/ccp15/repack.py', '        # Bit seven', '        s=config.read_text()', 'CPX-manager', 'Callback abort retains pending state for later rollback'),
    ('cpx-settlement', 'tools/ccp15/transaction.inc', 'REVERT:', 'FINISH:', 'CPX-manager', 'Matched profile restoration and mutable record commit'),
    ('mms-cpmsim-retire', 'src/banked/mms/resident.mac', 'RETIRE:', '        DB 0\n        END', 'MMS', 'Retire foreground ownership and grants on warm entry'),
    ('mms-romwbw-retire', 'src/banked/mms/rc/resident.mac', 'RETIRE:', '        DB 0\n        END', 'MMS', 'Retain platform-specific route back from teardown'),
    ('mms-cpmsim-hook', 'src/banked/mms/install.mac', 'WSTUB:', 'PUBEND:', 'platform/MMS', 'Installer supplies the warm retirement hook'),
    ('mms-romwbw-hook', 'src/banked/mms/rc/install.mac', 'WSTUB:', 'PUBEND:', 'platform/MMS', 'Installer supplies a different warm retirement hook'),
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ordered(text, *anchors):
    positions = []
    for anchor in anchors:
        require(text.count(anchor) == 1, 'Ambiguous ordering anchor: ' + anchor)
        positions.append(text.index(anchor))
    require(positions == sorted(positions), 'Ordering changed: ' + repr(anchors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT)
    args = parser.parse_args()
    output = args.output.resolve()
    patch = (ROOT / 'profiles/associations/layout.patch').read_text()
    targets = re.findall(r'^\+\+\+ b/(.+)$', patch, re.M)
    sources = sorted({row[1] for row in SPANS} | set(targets) | {
        'tools/build_banked.py', 'tools/build_banked_modules.py',
        'tools/build_banked_commands.py', 'tools/banked_mms.py',
        'tools/banked_cpx.py', 'tools/banked_shells.py', 'tools/ccp15/build.sh',
        'profiles/associations/layout.patch',
    })
    require(not subprocess.check_output(['git', 'diff', '--name-only', RELEASE, BASE, '--', *sources], cwd=ROOT),
            'Reviewed sources differ between release and Phase C')
    require(not subprocess.check_output(['git', 'diff', BASE, '--', *sources], cwd=ROOT),
            'Reviewed sources differ from pinned Phase C working source')
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for ident, path, start, end, owner, observation in SPANS:
        text = (ROOT / path).read_text()
        require(text.count(start) == 1, 'Ambiguous start: ' + ident)
        first = text.index(start)
        require(text[first:].count(end) == 1, 'Ambiguous end: ' + ident)
        last = text.index(end, first)
        require(first < last, 'Empty span: ' + ident)
        rows.append([ident, path, text[:first].count('\n') + 1,
                     text[:last].count('\n') + 1, owner, observation])
    with (output / 'source-review.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['id', 'source', 'first_line', 'end_line_exclusive', 'owner', 'observation'])
        writer.writerows(rows)

    # Apply the production association profile without creating product media.
    with tempfile.TemporaryDirectory() as temp:
        staged = Path(temp)
        for path in set(targets) | {'src/banked/system.mac'}:
            dest = staged / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        subprocess.run(['git', 'apply', '--whitespace=error', '-'],
                       cwd=staged, input=patch.encode(), check=True)
        console = (staged / 'src/banked/console.mac').read_text()
        console = console[console.index('CANCEL:'):console.index('; Use the trial')]
        ordered(console, 'CALL CHECKVIEW', 'CALL CS_CANCEL', 'CALL 04903H',
                'CALL PDSWARM', 'CALL CLEAN', 'JP CCP_BOOTCMD')
        launch = (staged / 'src/banked/launch.mac').read_text()
        launch = launch[launch.index('LOADED:'):launch.index('NEXTREC:')]
        ordered(launch, 'CALL RESTUSER', 'CALL 04900H', 'CALL RESETDMA', 'JP SWEEPCOM')
        # kernel() is a pure source generator. The association patch changes
        # a later builder method, not this function. It is not assembled here.
        sys.path.insert(0, str(ROOT / 'tools'))
        modules = importlib.import_module('build_banked_modules')
        original = modules.base.BANK
        try:
            modules.base.BANK = staged / 'src/banked'
            kernel = modules.kernel()
        finally:
            modules.base.BANK = original
        warm = kernel[kernel.index('RESTART:'):kernel.index('FRESH:')]
        ordered(warm, 'LD (OPENED),A', 'CALL ROUTEX', 'CALL MONSWITCH+3',
                'CALL RELINK', 'JP RESUMECCP')
        require('Any warm disk access fails' not in warm, 'Prototype trap retained')
        excerpts = ('; Static staged console return excerpt; unresolved symbols remain.\n' + console
                    + '\n; Static staged load finish excerpt.\n' + launch
                    + '\n; Module-builder warm source before later includes/platform linking.\n' + warm)
        (output / 'composed-order.mac.txt').write_text(excerpts)

    profiles = list(csv.DictReader((ROOT / 'docs/engineering/evidence/ccp16-kernel-boundary/profiles.csv').open()))
    require(len(profiles) == 8, 'Profile set changed')
    require(sum(int(p['images']) for p in profiles) == 20, 'Inherited image count changed')
    for profile in profiles:
        require(int(profile['rsx_slots']) == 7, 'Admission budget changed')
        require(int(profile['mms_code_bytes']) <= 512, 'Fixed MMS budget changed')
        require(int(profile['tpa_bytes']) == int(profile['profile'][-2:]) * 1024, 'TPA budget changed')
    manifest = dict(release=RELEASE, phase_c_base=BASE, kind='static source review; no new guest execution',
                    reviewed_spans=len(rows), source_files=len(sources),
                    association_patch_targets=len(targets),
                    inherited_profiles=len(profiles), inherited_images=20,
                    sources={path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in sources})
    (output / 'sources.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print(f'{len(rows)} reviewed source spans; {len(sources)} unchanged source files; '
          f'{len(targets)} profile patch targets; three staged ordering checks.')
    print('Eight inherited profile budgets checked; no emulator execution or resource saving claimed.')


if __name__ == '__main__':
    main()
