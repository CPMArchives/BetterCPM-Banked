"""Build optional 63 KiB linear and dual-layout RomWBW storage disks."""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory

from check_banked_calls import assemble, check
from check_banked_usb import build
from romwbw_media import DISKDEFS, SIZE

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / 'profiles/tpa63'
STOCK = 'd05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'


# CRC16-CCITT of the first 32 KiB of the stock RCZ80_std 3.6.0 ROM.
# The selector checks the running firmware. No ROM bytes go into the disk.
STOCK_CRC = 0x20A7


def stage(work, name, *, mms=False):
    """Apply only the target's layout changes in a fresh private build tree."""
    tree = work / name
    profile = PROFILES / name
    for folder in ('src', 'tools', 'metadata', 'sdk/banked', 'third_party/ted'):
        shutil.copytree(ROOT/folder, tree/folder, ignore=shutil.ignore_patterns('__pycache__'))
    for folder in ('src', 'tools'):
        shutil.copytree(profile/folder, tree/folder, dirs_exist_ok=True)
    subprocess.run(['git', 'apply', '--whitespace=nowarn', '-'], cwd=tree,
                   input=(profile/'layout.patch').read_bytes(), check=True)
    if mms:
        from banked_mms import stage_sources
        stage_sources(tree, rc=name == 'rc2014')
    return tree/'tools'


def stat_and_probes(w, low, high):
    """Use one shared directory. STAT selects the layout at execution time."""
    (w/'diskdefs').write_text(DISKDEFS)

    def cpm(tool, *args):
        subprocess.run([tool, '-T', 'raw', '-f', 'bettercpm-romwbw', *args], cwd=w, check=True)

    for name, disk in [('lo', low), ('hi', high)]:
        (w/f'{name}.dsk').write_bytes(disk)
        cpm('cpmcp', f'{name}.dsk', '0:stat.com', f'{name}.com')
    small, large = [(w/f'{name}.com').read_bytes() for name in ('lo', 'hi')]
    source = f'LOW_BYTES EQU {len(small)}\nHIGH_BYTES EQU {len(large)}\n'
    source += (PROFILES/'stat.mac').read_text()
    wrapper, _ = assemble(w, shutil.which('z80asm'), 'dualstat', source, 256)
    payload = wrapper + small + large
    check(256 + len(payload) < 0x7000, 'STAT overlaps relocation code')
    (w/'stat.com').write_bytes(payload)
    cpm('cpmrm', 'hi.dsk', '0:stat.com')
    cpm('cpmcp', 'lo.dsk', '0:big.com', 'max62.com')
    probe = (w/'max62.com').read_bytes()
    check(len(probe) == 62*1024, 'unexpected baseline probe')
    (w/'over62.com').write_bytes(probe + bytes(128))
    for name in ('stat.com', 'max62.com', 'over62.com'):
        cpm('cpmcp', 'hi.dsk', name, '0:'+name)
    return bytearray((w/'hi.dsk').read_bytes())


def combine(w, portable, enhanced, firmware, dest):
    """Pack both layouts without overlapping saved CONFIG and FDB sectors."""
    if firmware is not None:
        check(hashlib.sha256(firmware).hexdigest() == STOCK, 'expected stock RCZ80_std 3.6.0')
        check(binascii.crc_hqx(firmware[:32768], 65535) == STOCK_CRC, 'stock selector CRC')
    with portable.open('rb') as f, enhanced.open('rb') as g:
        header = f.read(1024)
        check(header == g.read(1024), 'IDE geometry differs')
        low, high = f.read(SIZE), g.read(SIZE)
    disk = stat_and_probes(w, low, high)
    for pos, expected in [(0x719, '1e23210090'), (0x77c, 'c300cc'), (0x1078, '11400019')]:
        data = bytes.fromhex(expected)
        check(disk[pos:pos+len(data)] == data, f'boot ABI changed at {pos:x}')
    check(low[4096:4896] == disk[4096:4896], 'portable reader mismatch')
    crc = STOCK_CRC
    src = f'ROMCRC EQU {crc}\n' + (PROFILES/'select.mac').read_text()
    src += (ROOT/'src/banked/crc.inc').read_text() + '\nPORTABLE: END\n'
    selector, symbols = assemble(w, shutil.which('z80asm'), 'selector', src, 0xe000)
    check(symbols['MAPEND'] - symbols['REMAP'] <= 36 and
          symbols['PORTABLE'] == 0xe000 + len(selector), 'selector mapping overflow')
    selector += low[0x1320:0x1480]
    check(len(selector) <= 1024 and set(disk[48*512:50*512]) == {229}, 'selector overlap')
    disk[0x6000:0x6000+len(selector)] = selector
    check(set(disk[43*512:48*512]) == {229}, 'installer overlap')
    disk[43*512:48*512] = disk[34*512:39*512]
    disk[34*512:39*512] = low[34*512:39*512]
    check(low[27*512:35*512] == disk[27*512:35*512], 'CONFIG cache mismatch')
    disk[0x71a] = 42
    disk[0x77c:0x77f] = bytes.fromhex('c300e0')
    # Mirror REMAP in select.mac. Reject changes in any shared core sector.
    for i in range(120):
        dst = i + 64
        if i < 55:
            dst = i + 184
        elif 71 <= i < 78:
            dst = i - 71 + 239
        elif 85 <= i < 94:
            dst = i - 85 + 246
        part = low[(i+64)*512:(i+65)*512]
        region = slice(dst*512, (dst+1)*512)
        if dst < 184:
            check(part == disk[region], f'shared core sector {dst} differs')
        else:
            check(set(disk[region]) == {229}, f'fallback overlaps sector {dst}')
            disk[region] = part
    with portable.open('rb') as f, dest.open('xb') as out:
        out.write(header)
        out.write(disk)
        f.seek(len(header) + SIZE)
        shutil.copyfileobj(f, out)


def boot_media(output, *, mms=False):
    """Export native sectors only. Never open a user device for writing."""
    ide = output/'Banked-USB.ide'
    image = output/'Banked-Boot.img'
    with ide.open('rb') as src:
        header = src.read(1024)
        check(header[:8] == b'1DED15C0' and ide.stat().st_size == 1024+16*SIZE,
              'expected a sixteen-slice EmulatorKit IDE disk')
        src.seek(1024+1024+384)
        check(src.read(2) == bytes.fromhex('5aa5'), 'missing RomWBW boot signature')
        src.seek(1024)
        with image.open('xb') as out:
            shutil.copyfileobj(src, out)
    check(image.stat().st_size == 16*SIZE, 'incomplete raw boot disk')
    with (output/'SHA256SUMS').open('x') as out:
        out.write(hashlib.sha256(image.read_bytes()).hexdigest()+'  '+image.name+'\n')
    with (output/'INSTALL.txt').open('xb') as out:
        if mms:
            out.write((ROOT/'docs/user/MMS.md').read_bytes()+b'\n')
        out.write((ROOT/'docs/user/INSTALL-ROMWBW.md').read_bytes())
    with ZipFile(output/'BetterCPM-Banked-RomWBW-Preview.zip', 'x', ZIP_DEFLATED) as package:
        for name in (image.name, 'SHA256SUMS', 'INSTALL.txt'):
            package.write(output/name, name)


def build_romwbw(w, kit, output, firmware=None, *, mms=False):
    tools = stage(w, 'rc2014', mms=mms)
    portable = w/'portable.ide'
    (w/'baseline').mkdir()
    build(w/'baseline', kit, portable, w/'62.json')
    (w/'high').mkdir()
    subprocess.run([sys.executable, '-B', tools/'check_banked_usb.py',
                    w/'high', '--build', kit, '--budget', w/'63.json'], check=True)
    combine(w, portable, w/'high/Banked-USB.ide', firmware,
            output/'Banked-USB.ide')
    boot_media(output, mms=mms)
    from build_banked_slices import export
    export(output)
    budget = {key: json.loads((w/(key+'.json')).read_text()) for key in ('62', '63')}
    for key, values in budget.items():
        check(values['tpa'] == int(key)*1024, 'TPA budget mismatch')
    slices = output/'loader-budget.json'
    budget['slices'] = json.loads(slices.read_text())
    (output/'memory-budget.json').write_text(json.dumps(budget, indent=2)+'\n')
    slices.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rom', type=Path, help='stock RCZ80_std.rom for the dual disk')
    parser.add_argument('--linear', action='store_true', help='build linear cpmsim disk')
    parser.add_argument('--mms', action='store_true',
                        help='link MMS into 63K profiles, leaving MD0 unclaimed')
    args = parser.parse_args()
    if args.mms and not __debug__:
        parser.error('MMS source checks require Python assertions')
    if not (args.linear or args.rom):
        parser.error('select --linear and/or --rom')
    kit, output = args.kit.resolve(), args.output.resolve()
    output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        if args.linear:
            tools = stage(w, 'linear', mms=args.mms)
            subprocess.run([sys.executable, '-B', tools/'build_banked_linear.py',
                            kit, output/'disks/drivea.dsk'], check=True)
        if args.rom:
            build_romwbw(w, kit, output, args.rom.read_bytes(), mms=args.mms)
        if args.mms:
            from banked_mms import package
            package(output, args.linear, bool(args.rom))


if __name__ == '__main__':
    main()
