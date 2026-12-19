"""Package a verified cpmsim floppy build with a launcher and printable inventory."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import json
import shutil
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
NAME = 'BetterCPM-Banked-1.0.3-RC2'


def guide(layout):
    text = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BetterCP/M Banked • 1.0.3 RC2 disk guide</title>
<style>
:root{color-scheme:light dark;--ink:#143f30;--paper:#f8f3e6;--rule:#acbfab;--accent:#825019}
@media(prefers-color-scheme:dark){:root{--paper:#0d1c15;--ink:#ccefc6;--accent:#ffd289;--rule:#456857}}
body{background:var(--paper);color:var(--ink);max-width:58rem;margin:auto;padding:3vw;font:17px/1.48 system-ui}
h1,h2,h3,code,table,.label{font-family:ui-monospace,monospace}h1{letter-spacing:-.05em;line-height:1.12;font-size:clamp(2rem,5vw,3.4rem);margin:.4em 0}
h2{margin-top:2em;border-top:3px solid;padding-top:.6em}h3{margin-bottom:.3em}
a,.label{color:var(--accent);font-weight:bold}a{text-underline-offset:3px}
table{width:100%;border-collapse:collapse;font-size: .94em}td,th{padding:.4em;border-bottom:1px solid var(--rule);text-align:right}td:first-child,th:first-child{text-align:left}
code{overflow-wrap:anywhere}article{break-inside:avoid}p{max-width:75ch}section p{margin:0}
@media print{body{color:black;background:white;font-size:10pt}section{break-before:page}a{color:black}}
</style>
<header class="label">BETTERCP/M &nbsp; / &nbsp; BANKED &nbsp; / &nbsp; 1.0.3 RC2</header>
<h1>Distribution disks</h1>
<p>Start with <strong>800 KiB</strong> for the complete suite on A. Use 160 KiB to try
the 21-file minimum. Each row opens a complete packing list.</p>
<table id="index"><thead><tr><th>KiB</th><th>Disks</th><th>A0 files</th><th>Used¹</th><th>Free¹</th></tr></thead><tbody>"""
    sections = []
    previous = set()
    for row in layout:
        size = row['kib']
        a = row['disks'][0]
        names = set(a['files'])
        if not previous <= names:
            raise ValueError('A0 lost a command')
        text += f"""<tr><td><a href="#s{size}">{size}</a></td><td>{len(row['disks'])}</td>
        <td>{len(names)}</td><td>{a['used']}</td><td>{a['free']}</td></tr>"""
        reserved = size*a['off']/row['tracks']
        part = f"""<section id="s{size}"><h2>{size} KiB &nbsp; · &nbsp; {len(row['disks'])} disk(s)</h2>
        <p>System tracks occupy {reserved:g} KiB. Blocks are {row['block']//1024} KiB.
        Each directory has {row['entries']} entries. Files live in user area 0.</p>
        <p><code>{row['path']}</code></p>"""
        if previous and names-previous:
            part += '<h3>Added to A0</h3><code>'+' · '.join(sorted(names-previous))+'</code>'
        previous = names
        for d in row['disks']:
            image = 'drive'+d['area'][0].lower()+'.dsk'
            part += f"""<article><h3>{d['area']} [{d['name']}] &nbsp; {image}</h3>
            <p>{len(d['files'])} files · {d['used']} KiB allocated · {d['free']} KiB free</p>
            <code>{' &nbsp; '.join(sorted(d['files']))}</code></article>"""
        sections.append(part+'<p><a href="#index">Back to disk sizes</a></p></section>')
    text += """</tbody></table><small>¹ KiB on A. Used counts allocated file blocks.
    Free also accounts for system tracks, directory blocks and trailing partial blocks.</small>
    <h2>First boot</h2>
    <p>Extract the whole ZIP to a writable folder. On macOS, install the Apple Command
    Line Tools and Python 3. Open Terminal in the extracted folder and run
    <code>sh Start.command</code>. The first run builds the included cpmsim.
    To choose another size, run <code>sh Start.command 160</code> or substitute a size
    from the table. Use <code>250.25</code> for the 256,256-byte image.</p>
    <p>Press Return to boot. At <code>A0 [ROOT]&gt;</code> try <code>DIR</code>,
    <code>HELP STAT</code>, <code>STAT MEM /PAUSE</code> or <code>CONFIG</code>.
    Use <code>H0:</code> for scratch files and <code>ROOT:</code> to return.
    Type <code>EXIT</code> to halt. For recovery, press R at the boot prompt.
    V verifies the system and M skips startup for one boot.</p>
    <p>Each size has its own writable <code>state</code> folder. Run one session
    per size. Keep all images in a set together. To reset a set, exit and rename
    its state subfolder as a backup. The launcher creates fresh copies next time.
    Transfer individual files from older versions. Their drive layouts differ.</p>
    <h2>Media and compatibility</h2>
    <p>The included patched cpmsim runs the BASIC console, ABI 2, 8000h split.
    Each A image includes the bootstrap, recovery console and filesystem.
    All distribution disks are mounted together. The launcher creates empty
    work drives for the remaining letters. Stop the emulator before changing images.</p>
    <p>These are reference emulator geometries. Matching capacity alone does
    not establish compatibility with a physical drive or another BIOS.
    Each set includes cpmtools diskdefs keyed by lowercase drive letter.
    In the disk folder, try <code>cpmls -T raw -f a drivea.dsk</code>.</p>
    <p>CPX LIST reports a fixed command processor. Dynamic package loading is deferred.
    FDB and its viewer stay with DISK.FDB. Keep the default drive assignments
    for access to overlays, help and LINK. The working boot disk needs free space
    for the SUBMIT queue. Smaller disks have little room for new files.</p>"""
    return text+''.join(sections)+'</html>\n'


def package(kit, disks, output):
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)/NAME
        dest.mkdir()
        for src in ('licenses','runtime','Documentation'):
            shutil.copytree(kit/src,dest/src,ignore=shutil.ignore_patterns('*.o','*.d','cpmsim.exe','.DS_Store'))
        (dest/'runtime/cpmsim/cpmsim').unlink(missing_ok=True)
        shutil.copytree(disks,dest/'disks')
        shutil.copy2(ROOT/'packaging/banked-floppies/Start.command',dest/'Start.command')
        (dest/'Disk-guide.html').write_text(guide(json.loads((disks/'layout.json').read_text())))
        (dest/'README.txt').write_text("""BetterCP/M Banked 1.0.3 RC2  |  cpmsim floppy distribution

Open Disk-guide.html for the capacity table, packing lists and recovery steps.
On macOS with Python 3 and Apple Command Line Tools, run sh Start.command
in this directory. Press Return to boot. Type EXIT to halt.
Use sh Start.command 160 to select the smallest set. The default is 800 KiB.
Run shasum -a 256 -c SHA256SUMS to verify the factory files.

The Reference Manual for Standard describes some commands and features
that differ on Banked. Prefer the included disk guide and guest HELP.
CPX LOAD and UNLOAD are unavailable. This build has no resident RCP.CPX.

To rebuild with Python 3, cpmtools and z80asm on PATH, from source run
python3 -B tools/build_banked_floppies.py build .. ../../rebuilt-disks
python3 -B tools/check_banked_floppies.py .. ../../rebuilt-disks ../runtime/cpmsim/cpmsim
The factory subdirectory contains the RC1 B, C and D build inputs only.
The launcher uses the nine RC2 sets under disks. The source/demo image
supplies qualification fixtures. Its contents are excluded from the sets.
""")
        for folder in ('src','tools','metadata','sdk','packaging/banked-floppies'):
            shutil.copytree(ROOT/folder,dest/'source'/folder,
                            ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
        for folder in ('profile','demo','third_party','LICENSES'):
            shutil.copytree(kit/'source'/folder,dest/'source'/folder)
        for file in ('LICENSE','NOTICE','COPYING'):
            shutil.copyfile(ROOT/file,dest/'source'/file)
        inputs = Path('factory/basic/abi2/8000')
        (dest/inputs).mkdir(parents=True)
        for d in 'bcd':
            shutil.copyfile(kit/inputs/f'drive{d}.dsk',dest/inputs/f'drive{d}.dsk')
        result = subprocess.check_output([sys.executable,'-B',ROOT/'tools/check_banked_floppies.py',
                                          dest,dest/'disks',kit/'runtime/cpmsim/cpmsim'],text=True)
        (dest/'Qualification.txt').write_text('Capacity in KiB / console checks / outcome\n'+result)
        print(result)
        files = sorted(p for p in dest.rglob('*') if p.is_file())
        (dest/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(dest))+'\n' for p in files))
        with ZipFile(output,'x',ZIP_DEFLATED,compresslevel=6) as archive:
            for p in files+[dest/'SHA256SUMS']:
                archive.write(p,p.relative_to(dest.parent))


if __name__=='__main__':
    package(*(Path(p).resolve() for p in sys.argv[1:]))
