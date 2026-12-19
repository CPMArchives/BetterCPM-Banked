"""Check proposed distributions against real guest files in a 1.0.3 kit.
Temporary images are allocation tests only. No boot code is written.
"""
from pathlib import Path
from collections import Counter
from math import ceil
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
from build_banked import disk_definition
from fdf_format import select_fdf

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT/'metadata/banked-floppy-packing.json').read_text())
GROUPS = {k:[n if '.' in n else n+'.COM' for n in names.split()]
          for k,names in PLAN['groups'].items()}


def run(work, cmd, fmt, *args):
    return subprocess.check_output([cmd,'-T','raw','-f',fmt,*args],cwd=work,text=True)


def plan(kit, work):
    defs = work/'diskdefs'
    defs.write_text(''.join(disk_definition(select_fdf(ROOT/'metadata/DISK.FDF',f),f)
                            for f in ['MMI008','MMF055']))
    source = kit/'factory/basic/abi2/8000'
    payload = work/'payload'
    payload.mkdir()
    for drive, fmt in [('b','MMI008'),('c','MMF055'),('d','MMI008')]:
        run(work,'cpmcp',fmt,source/f'drive{drive}.dsk','0:*',payload)
    # Budget one record for startup and the same size as the sample NDR set.
    # These two placeholders never leave the temporary test area.
    (payload/'system.ndr').write_bytes(bytes((payload/'work.ndr').stat().st_size))
    (payload/'startup.sub').write_bytes(bytes(128))
    expected = Counter(p.name.upper() for p in payload.iterdir())
    if Counter(n for files in GROUPS.values() for n in files)!=expected:
        raise ValueError('update packing groups for changed distribution')
    result = []
    for size,tracks,block,entries,volumes in PLAN['profiles']:
        raw = int(size*1024)
        track, rem = divmod(raw,tracks)
        if rem or track%128 or len(volumes)>6:
            raise ValueError(size)
        row = dict(kib=size,tracks=tracks,block=block,entries=entries,disks=[])
        found = []
        for idx,(name,groups) in enumerate(volumes.items()):
            if groups == 'all':
                groups = ' '.join(GROUPS)
            elif groups == 'all-except-supplements':
                supplements = volumes['UTILS'].split()
                groups = ' '.join(k for k in GROUPS if k not in supplements)
            files = [n for k in groups.split() for n in GROUPS[k]]
            found.extend(files)
            drive = chr(65+idx)+'0:'
            off = ceil(PLAN['system_budget_kib']*1024/track) if idx==0 else int(size >= 250)
            fmt = f'p{raw}v{idx}'
            with defs.open('a') as stream:
                stream.write(f'diskdef {fmt}\n seclen 128\n tracks {tracks}\n sectrk {track//128}\n'
                             f' blocksize {block}\n maxdir {entries}\n boottrk {off}\n os p2dos\nend\n')
            image = work/'scratch.dsk'
            image.write_bytes(bytes(off*track)+b'\xe5'*(raw-off*track))
            inputs = [payload/n.lower() for n in files]
            run(work,'cpmcp',fmt,image,*inputs,'0:')
            output = work/f'{fmt}-files'
            output.mkdir()
            run(work,'cpmcp',fmt,image,'0:*',output)
            for p in inputs:
                if p.read_bytes()!=(output/p.name).read_bytes():
                    raise ValueError((fmt,p,p.stat().st_size,(output/p.name).stat().st_size, next((i for i,(a,b) in enumerate(zip(p.read_bytes(),(output/p.name).read_bytes())) if a!=b),None)))
            directory = image.read_bytes()[off*track:off*track+entries*32]
            used_entries = sum(x!=229 for x in directory[::32])
            used = sum(ceil(p.stat().st_size/block)*block for p in inputs)
            free = ((raw-off*track)//block-ceil(entries*32/block))*block-used
            if free<PLAN['minimum_free_kib']*1024 or used_entries+2>entries:
                raise ValueError((fmt,free,used_entries))
            row['disks'].append(dict(area=drive,name=name,off=off,used=used//1024,
                                     free=free//1024,slots=used_entries,groups=groups,files=files))
        if Counter(found)!=expected:
            raise ValueError((size,Counter(found)-expected,expected-Counter(found)))
        root = row['disks'][0]
        if root['name'] != 'ROOT' or not set(GROUPS['Core']).issubset(root['files']):
            raise ValueError((size, 'missing A0 essentials'))
        if len(volumes) > 1:
            utils = row['disks'][1]
            if utils['name'] != 'UTILS' or 'CPX.COM' not in utils['files']:
                raise ValueError((size, 'expected CPX.COM on B0'))
        row['path']='PATH '+' '.join(d['area'] for d in row['disks'])
        result.append(row)
    return result


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        print(json.dumps(plan(Path(sys.argv[1]).resolve(),Path(tmp)),indent=2))
