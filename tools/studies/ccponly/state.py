"""Adapt the unmodified provider trial to an explicitly pinned integration build."""
import hashlib
import json
from pathlib import Path
import os
import sys

def run():
    study = Path(sys.argv[2]).resolve()
    digest = json.loads(Path(sys.argv[3]).read_text())[sys.argv[1]]
    trial = study/'trial.py'
    if hashlib.sha256(trial.read_bytes()).hexdigest() != 'c2ae4af7aeb1baf20118f9debde4039a0b5fe628dd282d4d9410ddf6c855c342':
        raise ValueError('Use the published PR 117 trial')
    text = trial.read_text()
    # The upstream trial pins its own media. Require the new manifest instead.
    start = text.index('if bulk:\n    key=')
    end = text.index('print(mode,digest', start)
    text = text[:start] + 'assert digest == expected\n' + text[end:]
    exec(compile(text, str(trial), 'exec'), dict(__file__=str(trial), expected=digest))

if __name__ == '__main__':
    if sys.argv[1] == 'manifest':
        root = Path(os.environ['MEDIA'])
        records = {}
        for mode in ('cp','cl','cm','rp','rl','rm'):
            folder = root/('plain' if mode.endswith('p') else 'enabled')
            path = folder/('Banked-Boot.img' if mode.startswith('r') else
                           '62/disks/drivea.dsk' if mode == 'cl' else 'disks/drivea.dsk')
            records[mode] = hashlib.sha256(path.read_bytes()).hexdigest()
        print(json.dumps(records, indent=2))
    else:
        run()
