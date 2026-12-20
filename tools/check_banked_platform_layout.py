"""Re-link disposable 1.0.3 images to measure MMU substitutions, without booting them."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

from build_banked_floppies import change, stage
from check_banked_calls import check
from check_banked_platform_gates import switches


def layout(staged, kit, target, relocate=False):
    tree = staged.parent / (target + ('-moved' if relocate else ''))
    shutil.copytree(staged, tree)
    tools = tree/'tools'
    bank = tree/'src/banked'
    script = tools/'build_banked_floppies.py'
    split = 'c000' if target == 'IMSAI' else '8000'
    change(script, 'builder.build(2,0x8000', 'builder.build(2,0x'+split)
    change(script, '    stat = builder.recovery_stat(report)',
           '    (ROOT/"link.json").write_text(json.dumps(report))\n'
           '    shutil.copytree(work, ROOT/"listing")\n    return')
    if target != 'cpmsim':
        rc = target == 'RC2014'
        gates = bank/'gates.mac'
        gates.write_text(switches(gates.read_text(), rc))
        # Sizing only. Check the shadow address against the actual listing below.
        for name in ('manager.mac', 'recovery-return.mac'):
            change(bank/name, 'IN A,(21)', 'LD A,(0FD92H)' if rc else 'IN A,(64)')
        change(bank/'memquery.mac', 'IN A,(22)', 'LD A,SPLIT/256')
        # The installer has no live AF and must not push into a private bank.
        change(bank/'bridge.mac', 'OUT (21),A', '''LD (0FD92H),A
        ADD A,A
        ADD A,32
        OUT (78H),A
        INC A
        OUT (79H),A''' if rc else 'OUT (64),A')
    if relocate:
        change(tools/'build_banked.py', 'SAVED_IMAGE = 0x2c00', 'SAVED_IMAGE = 0x2e00')
    # Only link the 800 KiB profile. Never write into the supplied kit.
    result = subprocess.run([sys.executable, '-B', script, '800', kit, staged.parent/'800'],
                            cwd=tree, capture_output=True, text=True)
    if target == 'RC2014' and not relocate:
        check(result.returncode != 0 and 'ValueError: invalid saved map staging' in result.stderr,
              'expected rejection of the original RC2014 staging layout: ' + result.stderr)
        print('RC2014 correctly rejected at 2C00')
        return
    check(result.returncode == 0, result.stderr)
    r = json.loads((tree/'link.json').read_text())
    parts = r['components']
    start = parts['common']['address']
    stop = start + parts['common']['size']
    check(r['common'] == 0xf900 and r['entry_guard'] + 32 <= 0xfe00, 'entry range')
    check(parts['os']['address'] + parts['os']['size'] <= parts['rawio']['address'], 'raw I/O')
    check(stop <= min(parts[k]['address'] for k in ('saved-map', 'monitor-switch')), 'staging')
    if relocate:
        check('fd92' in next(line for line in (tree/'listing/gates.lst').read_text().splitlines()
                             if 'SHADOW:' in line), 'shadow moved')
        check('MAPIMAGE EQU 11776' in (tree/'listing/recovery.mac').read_text(), 'stale map copy')
    if target == 'cpmsim':
        disk = (kit/'disks/800/drivea.dsk').read_bytes()
        for key in ('common', 'os', 'provider', 'bridge'):
            part = parts[key]
            offset = part['offset']
            check(sha256(disk[offset:offset+part['size']]).hexdigest() == part['sha256'], key)
        counts = {}
        for path in sorted((tree/'listing').glob('*.lst')):
            ops = re.findall(r'^[0-9a-f]{4}  (db|d3) 1[4567] .*?\b(?:IN|OUT)\s',
                             path.read_text(), re.M | re.I)
            if ops:
                counts[path.stem] = (ops.count('db'), ops.count('d3'))
                print(path.stem, 'reads', counts[path.stem][0], 'writes', counts[path.stem][1])
        check(counts == {'bridge': (0, 2), 'gates': (5, 13), 'manager': (1, 0),
                         'memquery': (1, 0), 'recovery-return': (1, 0), 'system': (5, 3)},
              'review MMU inventory')
    print(f"{target} staging {start:04X}..{stop-1:04X} stack end {r['entry_guard']+32:04X}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path, help='extracted Banked 1.0.3 release directory')
    kit = parser.parse_args().kit.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copyfile(kit/'disks/layout.json', root/'layout.json')
        stage(root/'stage')
        for target in ('cpmsim', 'IMSAI', 'RC2014'):
            layout(root/'stage', kit, target)
        layout(root/'stage', kit, 'RC2014', True)
