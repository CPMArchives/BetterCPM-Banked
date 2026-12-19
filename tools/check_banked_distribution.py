"""Inventory actual guest media, including files outside the Standard suite."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from build_banked import disk_definition
from fdf_format import select_fdf
from pack_banked_utilities import ROOT


def inventory(kit):
    commands = {name for name in json.loads((kit/'Utility-inventory.json').read_text())
                if name.endswith('.com')} - {'sysgen.com'}
    expected = {
        'B0': commands | set('cold.com dev.com env.com exit.com info.com monitor.com disk.fdb fdbview.ovl noah.ovl'.split()),
        'B31': {'startup.sub'},
        'C0': set('banked.txt help.lbr dasm.txt dasmcopy.txt linkcopy.txt tedcopy.txt zsm4copy.txt'.split()),
        'D0': set('ask.com ask.sub readme.txt work.ndr suppdisk.fdb suppdisk.fdf'.split()),
    }
    profiles = sorted((kit/'factory').glob('*/*/*'))
    if len(profiles)!=8 or len(commands)!=47:
        raise ValueError('incomplete factory or reference inventory')
    topics = {p.stem.lower() for p in (kit/'source/src/help').glob('*.HLP')}
    for name in expected['B0']:
        if name.endswith('.com') and name[:-4] not in topics:
            raise ValueError('missing topic '+name)
    with tempfile.TemporaryDirectory() as folder:
        defs = Path(folder)/'diskdefs'
        defs.write_text(''.join(disk_definition(select_fdf(ROOT/'metadata/DISK.FDF',key),key)
                                for key in ['MMI008','MMF055']))
        for image in profiles:
            observed = {}
            drives = json.loads((image/'map.json').read_text())['storage']['drives']
            for d, fmt in [('B','MMI008'),('C','MMF055'),('D','MMI008')]:
                if drives[d]['format']!=fmt:
                    raise ValueError((image,d,fmt))
                listing = subprocess.check_output(['cpmls','-T','raw','-f',fmt,
                    image/f'drive{d.lower()}.dsk'],cwd=folder,text=True)
                for item in listing.lower().split():
                    if item.endswith(':'):
                        area = d+item[:-1]
                    else:
                        observed.setdefault(area,set()).add(item)
            if observed!=expected:
                raise ValueError((image,observed))
            # Physical P includes the blank slice mounted as logical A.
            for letter in 'efghijklmnop':
                raw = (image/f'drive{letter}.dsk').read_bytes()
                if not raw or raw.count(0xe5)!=len(raw):
                    raise ValueError((image,letter))
    return dict(profiles=len(profiles), files={k:sorted(v) for k,v in expected.items()},
                blank_units='E-P', topics=len(topics-{'_index'}))


if __name__=='__main__':
    print(json.dumps(inventory(Path(sys.argv[1]).resolve()),indent=2))
