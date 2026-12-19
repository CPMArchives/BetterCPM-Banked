#!/usr/bin/env python3
"""Build a fresh cpmsim Banked 1.0.3 release from verified release downloads."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from banked_disk_set import inventory
from build_banked_utilities import ROOT, build

INPUTS = {
    'BetterCPM-Banked-1.0': 'f592966a8c779b4f34d171804c705bc9a899433a49e6c29b1c3616b49b219e36',
    'BetterCPM-1.4.1-System-cpmsim': '6ab88a95cf6c4afeb9efc3127048eef3ee272df03cdcaf687edf8a5e066cb8ad',
    'BetterCPM-Utilities-1.4.1-cpmsim': '15d3b237c374d3859838599a6696cb33197b8477287a09ee66def654731e7ac5',
    'BetterCPM-1.4.1-Documentation': 'bb39f0472e54a87bc1ca5f0b8fd068f701fcb2e4d8ea3556c810e1f6720b12d1',
}
LAYOUT = {
    'b': ('cr crcksum dasm ddt dlink dsym dump lzh md5sum search sq ted uncr unlzh usq zsm4 '
          'compare help noah patch admtst ansitst bye copy cpx dup ed era fdb mount pip '
          'r ren time type ver vt52tst w'),
}
EXTRAS = {
    'b': 'disk.fdb fdbview.ovl noah.ovl link.com',
    'c': 'help.lbr dasm.txt dasmcopy.txt tedcopy.txt zsm4copy.txt linkcopy.txt',
    'd': 'suppdisk.fdb suppdisk.fdf',
}
BUILT = set('fdb fdbview.ovl admtst ansitst copy cpx dup era help help.lbr mount noah noah.ovl pip ren ted time type ver vt52tst'.split())
NATIVE = set('config dir ndr path rsx stat submit xsub'.split())


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n')


def populate(tree, kit, standard, work):
    shutil.copyfile(ROOT/'sdk/banked/diskdefs', work/'diskdefs')
    from fdf_format import select_fdf
    from build_banked import disk_definition
    formats = {d:select_fdf(ROOT/'metadata/DISK.FDF',f) for d,f in
               [('b','MMI008'),('c','MMF055'),('d','MMI008')]}
    with (work/'diskdefs').open('a') as defs:
        for drive, fmt in formats.items():
            defs.write(disk_definition(fmt,drive))

    def cpm(tool, disk, *args, fmt='banked'):
        subprocess.run([tool,'-T','raw','-f',fmt,disk,*args],cwd=work,check=True)

    files = work/'files'
    files.mkdir()
    for disk in sorted(standard.glob('BetterCPM-*cpmsim/images/**/*.dsk')):
        if 'Work-' not in disk.name:
            cpm('cpmcp', disk, '0:*', files)
    shipped = {f.stem for f in files.glob('*.com')}
    routed = {name for names in LAYOUT.values() for name in names.split()}
    if shipped != routed | NATIVE | {'link','sysgen'}:
        raise ValueError('review changed inventory '+str(shipped ^ (routed | NATIVE | {'link','sysgen'})))
    write(kit/'Utility-inventory.json', {f.name:digest(f) for f in files.iterdir()})
    # Use the actual released SUBMIT. Only the destination of $$$.SUB
    # changes. The Banked CCP polls B, leaving A for the boot store.
    submit = (files/'submit.com').read_bytes()
    fcb = b'\x01$$$     SUB'
    if submit.count(fcb)!=1:
        raise ValueError('Standard SUBMIT output FCB drift')
    (work/'submit.com').write_bytes(submit.replace(fcb,b'\x02'+fcb[1:]))
    boot = work/'startup.sub'
    boot.write_bytes(b'B0:PATH B0:\r\nB0:INFO\r\n'.ljust(128,b'\x1a'))
    for src in sorted((tree/'factory').glob('*/*/*')):
        key = src.relative_to(tree/'factory')
        dest = kit/'factory'/key
        shutil.copytree(src,dest,dirs_exist_ok=True)
        disk = dest/'driveb.dsk'
        # Import selected native files from the builder's MMI008 staging
        # disk. Recreate the shipping volume from blank MMI008 media.
        native = work/'native'
        native.mkdir(exist_ok=True)
        system = 'config dev dir env exit info monitor ndr path rsx cold'.split()
        cpm('cpmcp',disk,*['0:'+n+'.com' for n in system],
            '31:stat.com','0:ask.com','0:work.ndr',native,fmt='b')
        (native/'banked.txt').write_bytes(
            b'B0: Utilities and overlays. B31: Startup. C0: Documentation. D0: Examples.\r\n'
            b'E through P are available for work. Keep A and P together on the host.\r\n'
            b'Try HELP STAT, STAT MEM /PAUSE, CONFIG or DIR B0:*.COM.\r\n'
            b'If PATH omits B0, type B0:HELP STAT or restore it with B0:PATH B0:.\r\n'
            b'At boot press R for recovery. V verifies, L shows the log and M skips startup.\r\n\x1a')
        (native/'ask.sub').write_bytes(b'XSUB\r\nASK\r\nfrom batch\r\nprice $$5\r\n\x1a')
        (native/'readme.txt').write_bytes(
            b'At D0> run SUBMIT ASK for batch input.\r\n'
            b'Load the directory example with NDR /LOAD D0:WORK.NDR.\r\n\x1a')
        for drive, extra in EXTRAS.items():
            volume = dest/f'drive{drive}.dsk'
            volume.write_bytes(b'\xe5'*formats[drive].image_bytes)
            items = []
            for name in LAYOUT.get(drive,'').split()+extra.split():
                filename = name if '.' in name else name+'.com'
                items.append(tree/'build/utilities'/filename.upper() if name in BUILT else files/filename)
            if drive=='b':
                items.extend(native/(n+'.com') for n in system+['stat'])
                items.extend([work/'submit.com',files/'xsub.com'])
                cpm('cpmcp',volume,boot,'31:',fmt=drive)
            if drive=='c':
                items.append(native/'banked.txt')
            if drive=='d':
                items.extend(native/n for n in ('ask.com','work.ndr','ask.sub','readme.txt'))
            cpm('cpmcp',volume,*items,'0:',fmt=drive)
        report = json.loads((dest/'map.json').read_text())
        report['data_sha256'] = digest(disk)
        for drive in 'bcd':
            report['storage']['drives'][drive.upper()]['sha256'] = digest(dest/f'drive{drive}.dsk')
        write(dest/'map.json', report)
        write(kit/'manifests'/key.with_suffix('.json'), inventory(dest))


def package(downloads, kit, work, *, stage=False):
    if kit.exists():
        raise FileExistsError(kit)
    for name, expected in INPUTS.items():
        path = downloads/(name+'.zip')
        if digest(path) != expected:
            raise ValueError(name+' checksum')
        with ZipFile(path) as z:
            z.extractall(work)
    (work/'BetterCPM-Banked-1.0').rename(kit)
    tree = work/'tree'
    build(tree)
    for variant in ('basic','ansi'):
        subprocess.run([sys.executable,'-B',tree/'tools/build_banked_modules.py',kit/'source/profile',
                        '--media','1=MMI008,2=MMF055,3=MMI008,14=MMF055','--demo',kit/'source/demo','--monitor',variant,'--output',tree/'factory'/variant],
                       check=True,cwd=tree)
    populate(tree, kit, work, work)
    for folder in ('src','tools','third_party/ted'):
        shutil.copytree(tree/folder,kit/'source'/folder,dirs_exist_ok=True)
    shutil.copytree(work/'BetterCPM-1.4.1-Documentation',kit/'Documentation/Standard-1.4.1')
    shutil.copytree(ROOT/'third_party/zsm4',kit/'source/third_party/zsm4')
    shutil.copyfile(ROOT/'docs/releases/BANKED-1.0.3-RC1.md',kit/'README.md')
    for name in ('BANKED-1.0.3-AUDIT.md','BANKED-1.x-ROADMAP.md'):
        shutil.copyfile(ROOT/'docs/engineering'/name, kit/'source/docs/engineering'/name)
    shutil.copyfile(kit/'README.md', kit/'source/docs/releases/BANKED-1.0.3.md')
    if not stage:
        evidence = ROOT/'docs/engineering/evidence/banked-1.0.3'
        results = json.loads((evidence/'utilities.json').read_text())
        if sorted(row['profile'] for row in results) != sorted(
                str(d.relative_to(kit/'factory')) for d in (kit/'factory').glob('*/*/*')):
            raise ValueError('qualification profile mismatch')
        for row in results:
            path = kit/'manifests'/(row['profile']+'.json')
            actual = sha256(json.dumps(json.loads(path.read_text()),sort_keys=True).encode()).hexdigest()
            if actual != row['manifest']:
                raise ValueError('qualification mismatch for '+row['profile'])
        shutil.copytree(evidence,kit/'source/docs/engineering/evidence/banked-1.0.3')
    meta = json.loads((kit/'RELEASE.json').read_text())
    meta['base_revision'] = meta.pop('revision')
    meta.pop('qualified_guest')
    meta.update(product='BetterCP/M Banked 1.0.3', candidate='RC1', status='unqualified' if stage else 'candidate', inputs=INPUTS)
    write(kit/'RELEASE.json', meta)
    (kit/'Start.command').chmod(0o755)
    (kit/'SHA256SUMS').write_text(''.join(f'{digest(f)}  {f.relative_to(kit)}\n'
        for f in sorted(kit.rglob('*')) if f.is_file() and f != kit/'SHA256SUMS'))


if __name__ == '__main__':
    if len(sys.argv) != 3 and not (len(sys.argv)==4 and sys.argv[3]=='--stage'):
        sys.exit('usage: pack_banked_utilities.py DOWNLOADS KIT [--stage]')
    with tempfile.TemporaryDirectory() as folder:
        package(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(folder), stage=len(sys.argv)==4)
