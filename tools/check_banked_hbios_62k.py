"""Boot the real Banked 1.0.3 core on emu_avw and optionally EmulatorKit RC2014. Engineering only."""
import argparse
import json
import os
import shutil
import subprocess
import struct
import sys
import time
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from build_banked_floppies import stage, change
from check_banked_calls import assemble, check
from romwbw_media import image
from test_romwbw_system import Terminal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'tools/fixtures/hbios103'
PROMPT = r'\rA0 \[ROOT\]> _ \rA0 \[ROOT\]> '


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def link(work, kit):
    # Keep the release generator, placement checks, boot CRCs and map IDs.
    tree = work/'tree'
    stage(tree)
    change(tree/'src/banked/info-variables.mac',
           'Try HELP, STAT MEM /PAUSE or CONFIG. EXIT halts cpmsim.',
           'Try BIG, STAT MEM /PAUSE or RSX LIST. A0 only.')
    tools = tree/'tools'
    shutil.copyfile(SRC/'bind.py', tools/'bind.py')
    base = tools/'build_banked.py'
    change(base, 'SAVED_IMAGE = 0x2c00', 'SAVED_IMAGE = 0x2e00')
    change(base, '        path.write_text(expand_layout(source)',
           '        from bind import bind\n        source = bind(name, source)\n'
           '        path.write_text(expand_layout(source)')
    change(base, 'free = 65536 - stack - 32', 'free = 0xfdf5 - stack - 32')
    change(base, 'Memory map (cpmsim)', 'Memory map (HBIOS)')
    # Insert live HBIOS counts between the title and the linked layout.
    change(base, "('BMLOW', header+b'$')",
           "('BMTITLE', header.split(b'\\r\\n', 2)[1]+b'\\r\\n$'), "
           "('BMLOW', header.split(b'\\r\\n', 2)[2]+b'$')")
    stat = tree/'src/banked/stat-log.inc'
    change(stat, '        LD DE,BMLOW',
           '        CALL CRLF\n        LD DE,BMTITLE\n        CALL PRINT\n'
           '        CALL HBBANKS\n        LD DE,BMLOW')
    with stat.open('a') as f:
        f.write('\n'+(ROOT/'src/banked/romwbw/stat-banks.inc').read_text())
    change(base, 'KiB physical RAM', 'KiB mapped RAM')
    change(base, "+ row(stack+32, free, 'Unassigned common RAM')",
           "+ row(stack+32, free, 'Free after startup')\n"
           "             + row(0xfdf5, 11, 'HBIOS bank translation')\n"
           "             + row(0xfe00, 512, 'HBIOS proxy')")
    script = tools/'build_banked_floppies.py'
    change(script, '    stat = builder.recovery_stat(report)', '''    (ROOT/'report.json').write_text(json.dumps(report))
    (ROOT/'core').write_bytes(builder.disk[:61440])
    (ROOT/'info.com').write_bytes(builder.assemble('info',0x100,includes={})[0])
    (ROOT/'stat.com').write_bytes(builder.recovery_stat(report))
    return''')
    shutil.copyfile(kit/'disks/layout.json', work/'layout.json')
    subprocess.run([sys.executable, '-B', script, '800', kit, work/'800'], check=True, cwd=tree)
    report = json.loads((tree/'report.json').read_text())
    check(report['common'] == 0xf900 and report['entry_guard']+32 <= 0xfdf0, 'TPA or proxy')
    parts = report['components']
    check(parts['common']['size'] <= 0x500 and parts['os']['size'] <= 0x130, 'staging overlap')
    check('ansi' not in parts and parts['recovery']['size'] <= 0x980, 'private I/O overlap')
    return report


def build_disk(work, kit):
    def asm(name, origin):
        path = ROOT/'src/banked/romwbw'/(name+'.mac')
        data, labels = assemble(work, shutil.which('z80asm'), name, path.read_text(), origin)
        if name == 'boot':
            check(labels['BANKSET']-labels['BANKGET'] == 6 and
                  labels['BANKEND']-labels['BANKGET'] == 11, 'common bank routine ABI')
        if name == 'io':
            check(labels['UNIT'] == 0x780f and labels['VECTOR'] == 0x7810 and
                  labels['RESCUE'] == 0x7814, 'boot unit ABI')
        return data

    boot = asm('boot', 4096)
    io = asm('io', 0x7800)
    check(len(io) <= 1024, 'I/O overlaps sector buffer')
    raw = bytearray(image(bytes(20480), boot, []))
    core = (work/'tree/core').read_bytes()
    raw[4096:5120] = io.ljust(1024, b'\0')
    raw[5120:5248] = core[:128]
    disk = bytearray((kit/'disks/800/drivea.dsk').read_bytes())
    disk[:len(core)] = core
    (work/'a.dsk').write_bytes(disk)
    (work/'diskdefs').write_bytes((ROOT/'sdk/banked/diskdefs').read_bytes()+b'\n'+
                                  (kit/'disks/800/diskdefs').read_bytes())

    def cpm(cmd, fmt, *args):
        subprocess.run([cmd, '-T', 'raw', '-f', fmt, *args], cwd=work, check=True)

    cpm('cpmcp', 'banked', kit/'source/demo/abi2/8000/driveb.dsk', '0:big.com', 'big.com')
    big = (work/'big.com').read_bytes()
    check(len(big) == 63488, 'maximum COM size')
    (work/'over.com').write_bytes(big+bytes(128))
    # Compare two complete CP/M records, independent of host byte-count metadata.
    (work/'banked.txt').write_bytes(
        b'BetterCP/M Banked 1.0.3 HBIOS study. BASIC console, A0 only.\r\n'
        b'Try BIG, RSX LIST, STAT MEM and OVER (deliberately too large).\r\n'
        b'Use a disposable image. R opens recovery. Configuration saves are unavailable.\r\n'.ljust(256, b'\x1a'))
    # Leave room for the oversize negative control on the temporary volume.
    cpm('cpmrm', 'a', 'a.dsk', '0:stat.com', '0:info.com', '0:cr.com', '0:uncr.com', '0:ted.com', '0:exit.com', '0:banked.txt')
    cpm('cpmcp', 'a', 'a.dsk', 'tree/stat.com', 'tree/info.com', 'banked.txt', 'big.com', 'over.com', '0:')
    raw[32768:32768+len(disk)] = (work/'a.dsk').read_bytes()
    return bytes(raw)


def ide_header(raw):
    # EmulatorKit ide.c uses a magic sector and an ATA IDENTIFY sector.
    # Disk LBA 0 follows these two host-only sectors.
    check(len(raw) == 260*4*16*512, 'expected one hd512 slice')
    words = [0]*256
    words[0] = 0x8040
    words[1] = words[54] = 260
    words[3] = words[55] = 4
    words[6] = words[56] = 16
    words[8] = words[57] = words[60] = len(raw)//512
    words[49] = 1 << 9
    words[53] = 1
    return b'1DED15C0'.ljust(512, b'\0') + struct.pack('<256H', *words)


def profile(work, tree, assembler, stock, count):
    """Reassemble only the HBIOS bank. Preserve the release loader and ROM disk."""
    source = work/'Source'
    bios = source/'HBIOS'
    if not source.exists():
        shutil.copytree(tree/'Source/HBIOS', bios)
        shutil.copyfile(tree/'Source/ver.inc', source/'ver.inc')
    (bios/'build.inc').write_text(
        '#DEFINE TIMESTAMP "2026-03-28"\n#DEFINE CONFIG "RCZ80_std"\n'
        '#INCLUDE "Config/RCZ80_std.asm"\n'
        f'APP_BNKS .SET {count}\n')
    subprocess.run([assembler, '-dROMBOOT', 'hbios.asm', 'profile.bin', 'profile.lst'],
                   check=True, cwd=bios)
    bank = bytearray((bios/'profile.bin').read_bytes())
    check(len(bank) == 32768, 'HBIOS bank length')
    check(bank[0x1e0:0x1e2] == bytes([0x8c-count, count]), 'unexpected HBIOS profile')
    bank[-1] = -sum(bank[:-1]) & 255
    rom = work/f'rc{count}.rom'
    rom.write_bytes(bank + stock.read_bytes()[32768:])
    return rom


def test(work, host, raw, rc=None, rom=None, count=3):
    prefix = ('rc-' if count == 3 else f'rc{count}-') if rc else ''
    header = ide_header(raw) if rc else b''
    disk = work/(prefix+'study.img')
    disk.write_bytes(header+raw)
    decoy = work/'decoy.img'
    blank = bytes(len(raw))
    decoy.write_bytes(blank)
    passed = []
    rescue = len(header)+4096+20
    for cycle, unit in enumerate((2, 2, 2) if rc else (3, 2, 2), 1):
        if cycle == 2:
            # One-shot request in the private I/O image, just like the launcher.
            with disk.open('r+b') as f:
                f.seek(rescue)
                f.write(b'R')
        if cycle == 3:
            # Preserve the two-boot persistence evidence before injecting a fault.
            contents = disk.read_bytes()
            check(contents[rescue] == ord('R'), 'boot request changed on disk')
            contents = contents[:rescue]+bytes(1)+contents[rescue+1:]
            damaged = bytearray(header+raw)
            records = [i for i in range(32768, 32768+61440, 128) if raw[i:i+4] == b'BCST']
            check(len(records) == 1, 'ambiguous startup record')
            damaged[len(header)+records[0]+12] ^= 1
            disk.write_bytes(damaged)
        if rc:
            cmd = [str(rc), '-b', '-a', '-f', '-r', str(rom), '-i', disk.name]
        else:
            # Move the disk between controllers. Never write to a stale unit.
            cmd = [str(host/'romwbw_emu'), '--romwbw='+str(host/'emu_avw.rom'),
                   f'--disk{unit-2}=study.img', f'--disk{3-unit}=decoy.img',
                   f'--boot={unit}', '--no-config', '--strict-io', '--escape=none',
                   '--max-instructions=800000000']
        term = Terminal(Path(cmd[0]), work, command=cmd)

        def type_line(command):
            if rc:
                for byte in (command+'\r').encode():
                    os.write(term.master, bytes([byte]))
                    time.sleep(0.065)
            else:
                os.write(term.master, (command+'\r').encode())

        try:
            if rc:
                term.expect(r'RomWBW HBIOS v3[.]6[.]0')
                term.expect(r'RCBus \[RCZ80_std\] Z80')
                term.expect('ROM VERIFY: .*PASS')
                term.expect('ACIA0: .*115200')
                term.expect(f'RAMDISK={(11-count)*32}KB')
                term.expect('Disk 2 +IDE0: +Hard Disk +8MB,LBA')
                term.expect(r'Boot \[H=Help\]:')
                time.sleep(0.35)  # ROM flushes input as the menu opens
                type_line('2')
            term.expect(f"Booting Disk Unit {unit}, Slice 0")
            if count < 3:
                term.expect('Banked needs 3 HBIOS application banks!')
                check(disk.read_bytes() == header+raw, 'short bank boot wrote to disk')
                return []
            term.expect('R: recovery  Enter: boot')
            menu = r'\[V\]erify .*\[H\]alt > '
            if cycle == 2:
                term.expect('BetterCP/M Banked recovery')
                term.expect(menu)
                os.write(term.master, b'v')
                term.expect(f'A: HBIOS unit 0x{unit:02X}')
                term.expect('Startup enabled')
                term.expect('Checks passed')
                term.expect(menu)
                passed.append([cycle, 'recovery V', 'boot unit and checks passed'])
                os.write(term.master, b'l')
                term.expect(r'Startup log[\r\n]+Verify[\r\n]+Checks passed')
                term.expect(menu)
                passed.append([cycle, 'recovery L', 'verify recorded'])
                os.write(term.master, b'b')
                term.expect('Checks passed')
            if cycle == 3:
                term.expect('BetterCP/M Banked recovery')
                term.expect('Startup failed')
                term.expect(menu)
                os.write(term.master, b'l')
                term.expect(r'Startup log[\r\n]+Normal boot[\r\n]+Startup failed')
                term.expect(menu)
                passed.append([cycle, 'bad startup checksum', 'automatic recovery and log'])
                os.write(term.master, b'm')
                term.expect('Startup skipped')
                term.expect('Using installed drive defaults')
                term.expect('Checks passed')
                term.expect(r'\rA0> _ \rA0> ')
                check(b'Named-directory set loaded' not in term.data, 'minimal ran startup')
                type_line('big')
                term.expect('62 KiB COM passed')
                term.expect(r'\rA0> _ \rA0> ')
                passed.append([cycle, 'recovery M', 'minimal boot and 62 KiB COM passed'])
                continue
            term.expect('BetterCP/M Banked 1.0.3 HBIOS study')
            term.expect('Named-directory set loaded')
            term.expect(PROMPT)
            if cycle == 2:
                passed.append([cycle, 'recovery B', 'normal startup returned to ROOT'])

            def send(command, marker):
                type_line(command)
                term.expect(marker, 8)
                term.expect(PROMPT, 8)
                passed.append([cycle, command, marker])

            send('big', '62 KiB COM passed')
            send('rsx list', r'NDR +2[.]0[\s\S]*TPA available: 62K')
            send('over', 'FILE WILL NOT FIT')
            banks = rf'RAM banks: 16 x 32 KiB = 512 KiB total +HBIOS application banks: {count}\b'
            marker = banks + r'[\s\S]*63488 bytes[\s\S]*FE00-FFFF +512 +HBIOS proxy'
            send('stat mem', marker)
            type_line('stat mem /pause')
            term.expect(marker, 12)
            term.expect('-- More --', 12)
            os.write(term.master, b' ')
            term.expect('Maximum loadable COM: 63488 bytes', 12)
            term.expect(PROMPT, 12)
            passed.append([cycle, 'stat mem /pause', 'bank counts, paging and maximum COM'])
            if cycle == 1:
                send('pip proof.txt=banked.txt[O]', '')
            send('type proof.txt', 'BetterCP/M Banked 1.0.3')
            send('big', '62 KiB COM passed')
            send('ver', 'BetterCP/M Banked 1.0.3')
        finally:
            term.close()
            (work/f'{prefix}boot{cycle}.log').write_bytes(term.data)
        if not rc:
            check(decoy.read_bytes() == blank, 'non-boot disk modified')
    check(decoy.read_bytes() == blank, 'recovery changed non-boot disk')
    check(disk.read_bytes()[:len(header)+32768+61440] == damaged[:len(header)+32768+61440],
          'minimal boot changed damaged system area')
    check(contents.startswith(header), 'IDE header overwritten')
    after = contents[len(header):]
    check(raw[:32768+61440] == after[:32768+61440], 'system tracks changed')
    check(raw[32768+819200:] == after[32768+819200:], 'write outside A')
    (work/'after.dsk').write_bytes(after[32768:32768+819200])
    for f in ('banked.txt', 'proof.txt'):
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'a', 'after.dsk', '0:'+f, f], cwd=work, check=True)
    check((work/'banked.txt').read_bytes() == (work/'proof.txt').read_bytes(), 'PIP mismatch')
    return passed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('host', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rc2014', type=Path, help='EmulatorKit rc2014 executable')
    parser.add_argument('--rc-rom', type=Path, help='unmodified RomWBW 3.6.0 RCZ80_std.rom')
    parser.add_argument('--romwbw-tree', type=Path, help='extracted RomWBW 3.6.0 source tree')
    parser.add_argument('--uz80as', type=Path, help='RomWBW uz80as executable')
    args = parser.parse_args()
    if bool(args.romwbw_tree) != bool(args.uz80as) or (args.romwbw_tree and not args.rc2014):
        parser.error('profile tests need --romwbw-tree, --uz80as, --rc2014 and --rc-rom')
    if bool(args.rc2014) != bool(args.rc_rom):
        parser.error('--rc2014 and --rc-rom are required together')
    if args.rc2014:
        check(digest(args.rc_rom) == 'd05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb',
              'unexpected RCZ80_std firmware')
    host, kit = args.host.resolve(), args.kit.resolve()
    for path, expected in (
        (kit/'disks/800/drivea.dsk', '6d2893fb50831e3beb3d12e573b40da835336c119cfd0e51f681af48bb086300'),
        (host/'romwbw_emu', 'ef364369012ee2a6f2bfb685c4249da120bb52d30ad5feb9cee235c882dc4474'),
        (host/'emu_avw.rom', '4b11402a29fad22de304775b7c415eb6a74600df06bd57828b9931a7e9693258'),
    ):
        check(digest(path) == expected, f'Unexpected input {path}')
    args.output.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        os.environ['XDG_CONFIG_HOME'] = str(work/'config')
        report = link(work, kit)
        raw = build_disk(work, kit)
        checks = test(work, host, raw)
        (args.output/'Banked-HBIOS.img').write_bytes(raw)
        shutil.copy2(SRC/'Run-Banked-HBIOS.command', args.output)
        record = dict(boot_units=[3, 2, 2], checks=checks, common=report['common'], bound=report['bound'],
                      free=0xfdf5-report['entry_guard']-32, image=sha256(raw).hexdigest(),
                      rom=digest(host/'emu_avw.rom'), simulator=digest(host/'romwbw_emu'),
                      big=digest(work/'big.com'))
        if args.rc2014:
            rc, rom = args.rc2014.resolve(), args.rc_rom.resolve()
            rc_checks = test(work, host, raw, rc, rom)
            check(rc_checks == checks, 'RC2014 qualification differs')
            ide = ide_header(raw)+raw
            (args.output/'Banked-RC2014.ide').write_bytes(ide)
            shutil.copy2(SRC/'Run-Banked-RC2014.command', args.output)
            record['rc2014'] = dict(boot_units=[2, 2, 2], rom=digest(rom), simulator=digest(rc),
                                    image=sha256(ide).hexdigest(), matched_checks=len(rc_checks))
            print('RC2014 PASS', len(rc_checks), 'checks')
            if args.romwbw_tree:
                profiles = {}
                for count in (3, 2, 7):
                    alt = profile(work, args.romwbw_tree, args.uz80as.resolve(), rom, count)
                    if count == 3:
                        check(alt.read_bytes() == rom.read_bytes(), 'stock ROM rebuild differs')
                        continue
                    trial = test(work, host, raw, rc, alt, count)
                    check([c[:2] for c in trial] == ([c[:2] for c in checks] if count >= 3 else []),
                          'unexpected alternate firmware checks')
                    profiles[str(count)] = dict(rom=digest(alt), first_bank=0x8c-count,
                                                refused=count < 3, checks=len(trial))
                    print('RC2014 PASS', count, 'application banks', flush=True)
                record['rc2014']['alternate_profiles'] = profiles
        (args.output/'result.json').write_text(json.dumps(record, indent=2)+'\n')
        for log in work.glob('*boot*.log'):
            shutil.copyfile(log, args.output/log.name)
        print('PASS', len(checks), 'checks,', record['free'], 'bytes free below proxy')
