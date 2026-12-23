"""Build local 1.1 candidate or release archives. No network, tags or release uploads."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build_banked_romwbw import ROOT, bootstrap
from build_banked_tpa import build_romwbw, stage
from build_qualified_cpmsim import build as build_sim


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return ''.join(f'{digest(data)}  {name}\n' for name,data in sorted(files.items())).encode()


def archive(dest, name, files, version):
    prefix = f'BetterCPM-Banked-{version}-{name}'
    files = dict(files)
    files.pop('SHA256SUMS', None)
    files['SHA256SUMS'] = manifest(files)
    target = dest/(prefix+'.zip')
    with ZipFile(target,'x',compression=ZIP_DEFLATED) as zipfile:
        for path,data in sorted(files.items()):
            info = ZipInfo(prefix+'/'+path)
            info.external_attr = (0o100755 if path.endswith('.command') else 0o100644)<<16
            zipfile.writestr(info,data,compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        for path,data in files.items():
            if z.read(prefix+'/'+path) != data:
                raise ValueError(path)
    return target


def build(work, dest, repository, final=False):
    version = '1.1' if final else '1.1-rc3'
    runtime = work/'sim'
    build_sim(repository,runtime,'linear')
    host = json.loads((runtime/'environment.json').read_text())
    common = {'RELEASE.md':(ROOT/'docs/releases/BANKED-1.1.md').read_bytes()}
    if not final:
        common['RELEASE.md'] = common['RELEASE.md'].replace(
            b'# BetterCP/M Banked 1.1\n', b'# BetterCP/M Banked 1.1 RC3\n', 1)
    for name in ('LICENSE','COPYING','NOTICE','LICENSES/CC-BY-4.0.txt'):
        common['licenses/BetterCPM/'+Path(name).name] = (ROOT/name).read_bytes()
    common['licenses/third_party/z80pack/LICENSE'] = (runtime/'z80pack/LICENSE').read_bytes()
    linear = dict(common)
    for name,expected in host['patched_input_sha256'].items():
        if name.startswith(('z80core/','iodevices/','cpmsim/srcsim/')) or name=='LICENSE':
            data = (runtime/'z80pack'/name).read_bytes()
            if digest(data) != expected:
                raise ValueError(name)
            linear['runtime/'+name] = data
    linear['Start.command'] = (ROOT/'packaging/banked-1.1/Start.command').read_bytes()
    kit = bootstrap(work,Path(shutil.which('z80asm')).resolve())
    for tpa,tools in [('62',ROOT/'tools'),('63',stage(work,'linear'))]:
        disk = work/tpa/'drivea.dsk'
        subprocess.run([sys.executable,'-B',tools/'build_banked_linear.py',kit,disk],check=True)
        linear['factory/'+tpa+'/drivea.dsk'] = disk.read_bytes()
    rom = work/'rom'
    rom.mkdir()
    build_romwbw(work,kit,rom)
    packages = [archive(dest,'cpmsim',linear,version)]
    for name,kind in [('Slices','Slice'),('Standalone','RomWBW')]:
        with ZipFile(rom/f'BetterCPM-Banked-{kind}-Preview.zip') as z:
            files = {p:z.read(p) for p in z.namelist()}
        packages.append(archive(dest,name,{**common,**files},version))
    (dest/'memory-budget.json').write_bytes((rom/'memory-budget.json').read_bytes())
    packages.append(dest/'memory-budget.json')
    (dest/'SHA256SUMS').write_bytes(manifest({p.name:p.read_bytes() for p in packages}))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('z80pack',type=Path,help='local Git checkout containing the pinned commit')
    parser.add_argument('output',type=Path)
    parser.add_argument('--final',action='store_true',help='build the 1.1 release packages without the RC3 suffix')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.output.exists():
        parser.error('choose a new output directory')
    with TemporaryDirectory() as tmp, TemporaryDirectory(dir=args.output.parent) as out:
        folder = Path(out)/'candidate'
        folder.mkdir()
        build(Path(tmp),folder,args.z80pack.resolve(),args.final)
        folder.rename(args.output)
