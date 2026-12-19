"""Boot the real Banked 1.0.3 core on the pinned emu_avw HBIOS. Engineering only."""
import argparse
import json
import os
import shutil
import subprocess
import sys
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
    tools = tree/'tools'
    shutil.copyfile(SRC/'bind.py', tools/'bind.py')
    base = tools/'build_banked.py'
    change(base, 'SAVED_IMAGE = 0x2c00', 'SAVED_IMAGE = 0x2e00')
    change(base, '        path.write_text(expand_layout(source)',
           '        from bind import bind\n        source = bind(name, source)\n'
           '        path.write_text(expand_layout(source)')
    change(base, 'free = 65536 - stack - 32', 'free = 0xfe00 - stack - 32')
    change(base, 'Memory map (cpmsim)', 'Memory map (HBIOS)')
    change(base, 'KiB physical RAM', 'KiB mapped RAM')
    change(base, "+ row(stack+32, free, 'Unassigned common RAM')",
           "+ row(stack+32, free, 'Free after startup')\n"
           "             + row(0xfe00, 512, 'HBIOS proxy')")
    script = tools/'build_banked_floppies.py'
    change(script, '    stat = builder.recovery_stat(report)', '''    (ROOT/'report.json').write_text(json.dumps(report))
    (ROOT/'core').write_bytes(builder.disk[:61440])
    (ROOT/'stat.com').write_bytes(builder.recovery_stat(report))
    return''')
    shutil.copyfile(kit/'disks/layout.json', work/'layout.json')
    subprocess.run([sys.executable, '-B', script, '800', kit, work/'800'], check=True, cwd=tree)
    report = json.loads((tree/'report.json').read_text())
    check(report['common'] == 0xf900 and report['entry_guard']+32 <= 0xfe00, 'TPA or proxy')
    parts = report['components']
    check(parts['common']['size'] <= 0x500 and parts['os']['size'] <= 0x130, 'staging overlap')
    check('ansi' not in parts and parts['recovery']['size'] <= 0x980, 'private I/O overlap')
    return report


def build_disk(work, kit):
    def asm(name, origin):
        path = ROOT/'src/banked/romwbw'/(name+'.mac')
        data, labels = assemble(work, shutil.which('z80asm'), name, path.read_text(), origin)
        if name == 'io':
            check(labels['UNIT'] == 0x780f, 'boot unit ABI')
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
        b'Use a disposable image. Recovery and configuration saves are unavailable.\r\n'.ljust(256, b'\x1a'))
    # Leave room for the oversize negative control on the temporary volume.
    cpm('cpmrm', 'a', 'a.dsk', '0:stat.com', '0:cr.com', '0:uncr.com', '0:ted.com', '0:exit.com', '0:banked.txt')
    cpm('cpmcp', 'a', 'a.dsk', 'tree/stat.com', 'banked.txt', 'big.com', 'over.com', '0:')
    raw[32768:32768+len(disk)] = (work/'a.dsk').read_bytes()
    return bytes(raw)


def test(work, host, raw):
    disk = work/'study.img'
    disk.write_bytes(raw)
    # Move the same disk between controllers. A stale unit must never be written.
    decoy = work/'decoy.img'
    blank = bytes(len(raw))
    decoy.write_bytes(blank)
    passed = []
    for cycle, unit in enumerate((3, 2), 1):
        cmd = [str(host/'romwbw_emu'), '--romwbw='+str(host/'emu_avw.rom'),
               f'--disk{unit-2}=study.img', f'--disk{3-unit}=decoy.img',
               f'--boot={unit}', '--no-config', '--strict-io', '--escape=none',
               '--max-instructions=800000000']
        term = Terminal(host/'romwbw_emu', work, command=cmd)
        try:
            term.expect(f"Booting Disk Unit {unit}, Slice 0")
            term.expect('BetterCP/M Banked 1.0.3 HBIOS study')
            term.expect('Named-directory set loaded')
            term.expect(PROMPT)

            def send(command, marker):
                os.write(term.master, (command+'\r').encode())
                term.expect(marker, 8)
                term.expect(PROMPT, 8)
                passed.append([cycle, command, marker])

            send('big', '62 KiB COM passed')
            send('rsx list', r'NDR +2[.]0[\s\S]*TPA available: 62K')
            send('over', 'FILE WILL NOT FIT')
            send('stat mem', r'63488 bytes[\s\S]*FE00-FFFF +512 +HBIOS proxy')
            if cycle == 1:
                send('pip proof.txt=banked.txt[O]', '')
            send('type proof.txt', 'BetterCP/M Banked 1.0.3')
            send('big', '62 KiB COM passed')
            send('ver', 'BetterCP/M Banked 1.0.3')
        finally:
            term.close()
            (work/f'boot{cycle}.log').write_bytes(term.data)
        check(decoy.read_bytes() == blank, 'non-boot disk modified')
    after = disk.read_bytes()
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
    args = parser.parse_args()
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
        record = dict(boot_units=[3, 2], checks=checks, common=report['common'], bound=report['bound'],
                      free=0xfe00-report['entry_guard']-32, image=sha256(raw).hexdigest(),
                      rom=digest(host/'emu_avw.rom'), simulator=digest(host/'romwbw_emu'),
                      big=digest(work/'big.com'))
        (args.output/'result.json').write_text(json.dumps(record, indent=2)+'\n')
        for log in work.glob('boot*.log'):
            shutil.copyfile(log, args.output/log.name)
        print('PASS', len(checks), 'checks,', record['free'], 'bytes free below proxy')
