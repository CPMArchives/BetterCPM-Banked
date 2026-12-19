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
from fdf_format import FDFFormat, select_fdf
from romwbw_media import DIRECTORY, DISKDEFS, SIZE, image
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
           'Try BIG, STAT MEM /PAUSE or RSX LIST. A: boot.')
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
    # The floppy FDF stores cylinders in one byte. Zero marks LBA media.
    # Only the HBIOS mapper consumes this binding. Its track is 16 bits.
    change(script, "saved_media='14=MMF055'", "saved_media='ccs'")
    change(base, 'fmt.dsm >= 1024', 'fmt.dsm >= 2048')
    change(script, '    formats = [geometry(row,v) for v in volumes]', '''
    formats = [fdf_format.FDFFormat('ROOT',64,5,31,1,2047,511,240,0,0,16,
                                    16,2,0,0,tuple(range(1,17)))] * 16
    ''')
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
                  labels['RESCUE'] == 0x7814 and labels['BASE'] == 0x7815 and
                  labels['COUNT'] == 0x781e and labels['SLOT'] == 0x7822 and
                  labels['FORMAT'] == 0x7823, 'boot unit ABI')
            mm = select_fdf(ROOT/'metadata/DISK.FDF', 'MMI008')
            ids = tuple(1+(n*6)%26+n//13 for n in range(26))
            ibm = FDFFormat('IBM3740',26,3,7,0,242,63,192,0,16,2,26,0,77,0,ids)
            data = bytearray(data)
            for label, fmt in [('MMBIND', mm), ('IBMBIND', ibm)]:
                start = labels[label]-origin
                data[start:start+64] = fmt.binding(3)
        return data

    boot = asm('boot', 4096)
    io = asm('io', 0x7800)
    check(len(io) <= 896, 'I/O overlaps image inventory')

    core = (work/'tree/core').read_bytes()
    disk = bytearray((kit/'disks/800/drivea.dsk').read_bytes())
    (work/'a.dsk').write_bytes(disk)
    (work/'diskdefs').write_bytes((ROOT/'sdk/banked/diskdefs').read_bytes()+b'\n'+
                                  (kit/'disks/800/diskdefs').read_bytes()+b'\n'+DISKDEFS.encode())

    def cpm(cmd, fmt, *args):
        subprocess.run([cmd, '-T', 'raw', '-f', fmt, *args], cwd=work, check=True)

    cpm('cpmcp', 'banked', kit/'source/demo/abi2/8000/driveb.dsk', '0:big.com', 'big.com')
    big = (work/'big.com').read_bytes()
    check(len(big) == 63488, 'maximum COM size')
    (work/'over.com').write_bytes(big+bytes(128))
    # Compare two complete CP/M records, independent of host byte-count metadata.
    (work/'banked.txt').write_bytes(
        b'BetterCP/M Banked 1.0.3 HBIOS study. BASIC console, A: boot.\r\n'
        b'Try BIG, RSX LIST, STAT MEM and OVER (deliberately too large).\r\n'
        b'Use a disposable image. R opens recovery. Configuration saves are unavailable.\r\n'.ljust(256, b'\x1a'))
    # Keep the existing MOUNT parser and read-only BDOS query.
    mount = (ROOT/'src/banked/mount-list.mac').read_text()
    mount = mount.replace('        LD A,(80H)', '        JP PARSE', 1)
    mount = mount.replace('        OR A', 'LIST:   LD A,(80H)\n        OR A', 1)
    mount = mount[:mount.index("        ADD A,'a'")] + """        LD A,(REQ+2)
        LD DE,NATIVE
        CP 64
        JR Z,SHOW
        LD DE,FLOPPY
        CP 40
        JR Z,SHOW
        LD DE,ARCHIVE
SHOW:   CALL PRINT
        JR NEXT
""" + mount[mount.index('HOLE:'):]
    mount = mount[:mount.index('TITLE:')] + """TITLE:  DB 'RomWBW boot slice and following volumes',13,10,'$'
SEP:    DB ':  $'
NATIVE: DB 'hd512   8 MiB$'
FLOPPY: DB 'MMI008  800 KiB$'
ARCHIVE: DB 'IBM 3740 read only$'
NL:     DB 13,10,'$'
EMPTY:  DB 'offline$'
HELPMSG: DB 'MOUNT /L or MOUNT D: 104 or MOUNT D: /U$'
REQ:    DS 80,0
        END
"""
    mount = mount[:mount.rindex('        END')] + (SRC/'mount.inc').read_text()
    (work/'mount.com').write_bytes(assemble(work, shutil.which('z80asm'), 'mount', mount, 256)[0])
    files = work/'files'
    files.mkdir()
    cpm('cpmcp', 'a', 'a.dsk', '0:*', files)
    # EXIT halts cpmsim. Keep the other distribution files.
    (files/'exit.com').unlink()
    for name in ('tree/stat.com', 'tree/info.com', 'mount.com', 'banked.txt', 'big.com', 'over.com'):
        shutil.copy(work/name, files)
    payload = [(f.name, f.read_bytes()) for f in sorted(files.iterdir())]
    raw = bytearray(image(bytes(20480), boot, payload))
    check(len(core) <= DIRECTORY-32768, 'reserved track overflow')
    raw[4096:5120] = io.ljust(1024, b'\0')
    raw[5120:5248] = core[:128]
    raw[32768:32768+len(core)] = core
    return bytes(raw)


def ide_header(raw, slices=1):
    # EmulatorKit ide.c uses a magic sector and an ATA IDENTIFY sector.
    # Disk LBA 0 follows these two host-only sectors.
    check(len(raw) == 260*4*16*512, 'expected one hd512 slice')
    words = [0]*256
    words[0] = 0x8040
    words[1] = words[54] = 260*slices
    words[3] = words[55] = 4
    words[6] = words[56] = 16
    sectors = len(raw)//512*slices
    words[8] = words[57] = words[60] = sectors & 65535
    words[58] = words[61] = sectors >> 16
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


def reject_media(work, rc, rom, ide):
    """The host emulator filters bad sizes before boot. Exercise the loader on RC2014."""
    disk = work/'invalid.ide'
    for case in ('short', 'mbr'):
        data = bytearray(ide)
        if case == 'short':
            # Remove one 64-sector cylinder and update ATA IDENTIFY.
            for word in (1, 54):
                struct.pack_into('<H', data, 512+word*2, 259)
            for word in (8, 57, 60):
                struct.pack_into('<H', data, 512+word*2, 259*64)
            del data[-32768:]
        else:
            data[1024+510:1024+512] = bytes.fromhex('55AA')
        disk.write_bytes(data)
        cmd = [str(rc), '-b', '-a', '-f', '-r', str(rom), '-i', disk.name]
        term = Terminal(rc, work, command=cmd)
        try:
            term.expect(r'Boot \[H=Help\]:')
            time.sleep(0.4)
            os.write(term.master, b'2')
            time.sleep(0.12)
            os.write(term.master, b'\r')
            term.expect('Booting Disk Unit 2, Slice 0')
            term.expect(r'entry @ 0x1000\][.]+!', 5)
        finally:
            term.close()
            (work/f'{case}-boot.log').write_bytes(term.data)
        check(disk.read_bytes() == data, f'{case} refusal modified media')


def test(work, host, raw, rc=None, rom=None, count=3):
    prefix = ('rc-' if count == 3 else f'rc{count}-') if rc else ''
    # Add the boundary probe only to the test copy.
    drives = 16 if rc and count == 3 else 1
    code = f'DRIVES EQU {drives}\n' + (SRC/'edge.mac').read_text()
    probe, _ = assemble(work, shutil.which('z80asm'), 'edge', code, 256)
    (work/'edge.com').write_bytes(probe)
    scratch = work/'test.dsk'
    scratch.write_bytes(raw)
    subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', scratch, 'edge.com',
                    '0:edge.com'], cwd=work, check=True)
    data = bytearray(scratch.read_bytes())
    slot = DIRECTORY + 511*32
    check(data[slot] == 0xe5 and data[-4096:] == b'\xe5'*4096, 'edge probe overlap')
    data[slot:slot+32] = struct.pack('<B11s4BH14x', 0, b'LAST    DAT', 0, 0, 0, 32, 2047)
    data[-128:] = b'Z'*128
    data[4096+30] = drives
    raw = bytes(data)
    # Slice 4 crosses the 16-bit LBA boundary. Guard both neighbors.
    index = 4 if rc and count == 7 else 0
    header = ide_header(raw, index+2 if index else drives) if rc else b''
    header += b'G'*(SIZE*index)
    tail = bytearray(b'T'*SIZE if index else b'')
    for drive in range(1, drives):
        volume = bytearray(b'\xe5'*SIZE)
        volume[slot:slot+32] = data[slot:slot+32]
        volume[-128:] = bytes([90+drive])*128
        tail.extend(volume)
    disk = work/(prefix+'study.img')
    disk.write_bytes(header+raw+tail)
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
            damaged = bytearray(header+raw+tail)
            records = [i for i in range(32768, DIRECTORY, 128) if raw[i:i+4] == b'BCST']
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
                term.expect(r'Disk 2 +IDE0: +Hard Disk +[0-9]+MB,LBA')
                term.expect(r'Boot \[H=Help\]:')
                time.sleep(0.35)  # ROM flushes input as the menu opens
                type_line(f'2.{index}' if index else '2')
            term.expect(f"Booting Disk Unit {unit}, Slice {index}")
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
                term.expect(marker, 45 if command == 'edge' else 8)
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
                send('edge', 'Final record passed')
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
    check(disk.read_bytes()[:len(header)+DIRECTORY] == damaged[:len(header)+DIRECTORY],
          'minimal boot changed damaged system area')
    check(contents.startswith(header), 'IDE header or earlier slice overwritten')
    after = contents[len(header):len(header)+SIZE]
    for drive in range(1, drives):
        tail[drive*SIZE-128:drive*SIZE] = bytes([165-drive])*128
    check(contents[len(header)+SIZE:] == tail, 'data slices or guard changed unexpectedly')
    check(after[-4096:-128] == raw[-4096:-128] and after[-128:] == b'\xa5'*128,
          'wrong final record or deblocking damage')
    check(disk.read_bytes() == damaged, 'minimal boot changed media')
    check(raw[:DIRECTORY] == after[:DIRECTORY], 'system tracks changed')
    check(len(after) == SIZE, 'slice size changed')
    (work/'after.dsk').write_bytes(after)
    for f in ('banked.txt', 'proof.txt'):
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', 'after.dsk', '0:'+f, f], cwd=work, check=True)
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
        record = dict(format='wbw_hd512', allocation_bytes=SIZE-DIRECTORY,
                      boot_units=[3, 2, 2], checks=checks, common=report['common'], bound=report['bound'],
                      free=0xfdf5-report['entry_guard']-32, image=sha256(raw).hexdigest(),
                      rom=digest(host/'emu_avw.rom'), simulator=digest(host/'romwbw_emu'),
                      big=digest(work/'big.com'))
        if args.rc2014:
            rc, rom = args.rc2014.resolve(), args.rc_rom.resolve()
            rc_checks = test(work, host, raw, rc, rom)
            check(rc_checks == checks, 'RC2014 qualification differs')
            reject_media(work, rc, rom, ide_header(raw)+raw)
            boot = bytearray(raw)
            boot[4096+30] = 16
            ide = ide_header(raw, 16)+boot+b'\xe5'*(15*SIZE)
            shutil.copy2(SRC/'sigm_media.py', args.output)
            (args.output/'Banked-RC2014.ide').write_bytes(ide)
            shutil.copy2(SRC/'Run-Banked-RC2014.command', args.output)
            record['rc2014'] = dict(native_drives=16, final_records_verified=16, boot_units=[2, 2, 2], rom=digest(rom), simulator=digest(rc),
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
                                                boot_slice=4 if count == 7 else 0, refused=count < 3, checks=len(trial))
                    print('RC2014 PASS', count, 'application banks', flush=True)
                record['rc2014']['alternate_profiles'] = profiles
        (args.output/'result.json').write_text(json.dumps(record, indent=2)+'\n')
        for log in work.glob('*boot*.log'):
            shutil.copyfile(log, args.output/log.name)
        print('PASS', len(checks), 'checks,', record['free'], 'bytes free below proxy')
