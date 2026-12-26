"""Stage the optional resolver before the normal platform and TPA profiles."""
from pathlib import Path
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT/'profiles/associations'


def stage(target):
    for folder in ('src', 'tools', 'metadata', 'sdk/banked', 'third_party/ted',
                   'third_party/z80pack/patches', 'profiles/tpa63', 'docs/user', 'specifications'):
        shutil.copytree(ROOT/folder, target/folder, symlinks=True,
                        ignore=shutil.ignore_patterns('__pycache__'))
    # These live ranges are filled after loading the static image.
    prompt = (target/'src/banked/prompt.inc').read_text()
    if not all(item in prompt for item in ('P_FMT EQU 01718H', 'P_LINE EQU 01758H',
                                            'CP (P_LINE AND 255)+63')):
        raise ValueError('Recheck the prompt buffers before placing the decoder at 1798h')
    patch = (PROFILE/'layout.patch').read_bytes()
    subprocess.run(['git', 'apply', '--whitespace=error', '-'], cwd=target,
                   input=patch, check=True)
    shutil.copyfile(PROFILE/'ASSOC.HLP', target/'src/banked/help/ASSOC.HLP')
    return target


def verify_assoc_help(library):
    """A directory entry alone does not make a readable HELP topic."""
    directory_end = 128 * struct.unpack_from('<H', library, 14)[0]
    for pos in range(32, directory_end, 32):
        if library[pos:pos+12] != b'\0ASSOC   HLP':
            continue
        start, count = struct.unpack_from('<HH', library, pos+12)
        member = library[start*128:(start+count)*128]
        source = (PROFILE/'ASSOC.HLP').read_text(encoding='ascii')
        expected = source.replace('\n', '\r\n').encode('ascii') + b'\x1a'
        if not member.startswith(b'# ASSOC - ') or not member.startswith(expected):
            raise ValueError('Missing ASSOC heading or stale HELP text')
        return
    raise ValueError('HELP is missing ASSOC')


def verify_media(output, rom):
    """Read the installed utilities back from the public disk layouts."""
    from hashlib import sha256
    from tempfile import TemporaryDirectory
    from romwbw_media import DISKDEFS, SIZE

    images = [output/'disks/drivea.dsk', output/'62/disks/drivea.dsk']
    if rom:
        images.append(output/'Banked-Boot.img')
    reference = None
    rows = []
    for image in images:
        with TemporaryDirectory() as tmp:
            w = Path(tmp)
            with image.open('rb') as f:
                (w/'boot.img').write_bytes(f.read(SIZE))
            (w/'diskdefs').write_text(DISKDEFS)
            for name in ('ecp.com','config.com','help.lbr'):
                subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',
                                'boot.img','0:'+name,name], cwd=w, check=True)
            resolver = (w/'ecp.com').read_bytes()
            if not resolver or (reference is not None and resolver != reference):
                raise ValueError('Mismatched association resolver')
            reference = resolver
            if b'/ASSOC' not in (w/'config.com').read_bytes():
                raise ValueError('CONFIG is missing /ASSOC')
            verify_assoc_help((w/'help.lbr').read_bytes())
        rows.append(sha256(image.read_bytes()).hexdigest()+'  '+str(image.relative_to(output)))
    shutil.copyfile(ROOT/'docs/user/ASSOCIATIONS.md', output/'ASSOCIATIONS.md')
    (output/'Association-SHA256SUMS').write_text('\n'.join(rows)+'\n')
