"""Compare actual CP/M files on each factory set with the release inventory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from pack_banked_utilities import ROOT, LAYOUT, NATIVE, digest


def compare(kit):
    standard = json.loads((kit/'Utility-inventory.json').read_text())
    names = {k for k in standard if k.endswith('.com')}
    assert len(names) == 48
    profiles = {}
    for image in sorted((kit/'factory').glob('*/*/*')):
        with tempfile.TemporaryDirectory() as tmp:
            from build_banked import disk_definition
            from fdf_format import select_fdf
            (Path(tmp)/'diskdefs').write_text(disk_definition(select_fdf(ROOT/'metadata/DISK.FDF','MMI008')))
            for drive, commands in LAYOUT.items():
                commands += ' '+' '.join(sorted(NATIVE))+' link'
                subprocess.run(['cpmcp','-T','raw','-f','banked',image/f'drive{drive}.dsk',
                                *['0:'+n+'.com' for n in commands.split()],tmp],
                               cwd=tmp,check=True)
            files = {f.name:digest(f) for f in Path(tmp).glob('*.com')}
            assert set(files) == names-{'sysgen.com'}
            profiles[str(image.relative_to(kit/'factory'))] = files
    assert len(profiles)==8
    same = sorted(k for k in names if all(p.get(k)==standard[k] for p in profiles.values()))
    return dict(unchanged=same, adapted=sorted(names-set(same)-{'sysgen.com'}),
                offline=['sysgen.com'], profiles=profiles)


if __name__=='__main__':
    print(json.dumps(compare(Path(sys.argv[1]).resolve()),indent=2,sort_keys=True))
