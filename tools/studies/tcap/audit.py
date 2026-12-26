"""Run from repo root with kit directory, emulator directory, cp|rom, 62|63, new output directory."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root/'tools'))
from check_banked_calls import assemble, check
from check_banked_linear import session
from check_banked_tpa import HIGH, LOW
from check_banked_usb import boot, SIZE, ide_header
from romwbw_media import DISKDEFS


def replay(log):
    """Only the first ANSI test page. Reject unexpected sequences."""
    screen = [[('#', False)] * 80 for _ in range(24)]
    row, col, reverse = 17, 23, False
    page = log[log.index(b'\x1b[2J\x1b[HANSI monitor'):].split(b'Press a key', 1)[0]
    for token in re.findall(rb'\x1b\[[0-9;]*[A-Za-z]|.', page, re.S):
        if token == b'\x1b[2J':
            screen = [[(' ', False)] * 80 for _ in range(24)]
        elif token == b'\x1b[H':
            row = col = 0
        elif token.startswith(b'\x1b[') and token.endswith(b'H'):
            row, col = [int(x)-1 for x in token[2:-1].split(b';')]
        elif token == b'\x1b[K':
            screen[row][col:] = [(' ', reverse)] * (80-col)
        elif token in (b'\x1b[7m', b'\x1b[0m'):
            reverse = token == b'\x1b[7m'
        elif token == b'\r':
            col = 0
        elif token == b'\n':
            row += 1
        else:
            check(len(token) == 1 and 32 <= token[0] < 127, repr(token))
            screen[row][col] = chr(token[0]), reverse
            col += 1
    lines = [''.join(c for c, _ in line) for line in screen]
    check(lines[5][10:].rstrip() == 'Marker: row 5, column 10.', 'position')
    check(lines[7].rstrip() == 'Normal Reverse Normal', 'text')
    check([i for i, (_, attr) in enumerate(screen[7]) if attr] == list(range(7, 14)), 'reverse')
    check(lines[9].rstrip() == 'Erase KEEP' and not lines[23].strip(), 'erase')


def verify(log, k):
    packet = (b'4100010101 Q1:\x1b[5;10H\x1b[7mA\x1b[0m\x1b[6;11HB\x1b[K'
              b'\x1b[7;12HC\x1bY(,D\x1b=)-EKEY?1B5B41 ENDQ1')
    limit = b'PASS 64512 through FCFFh' if k == 63 else b'62 KiB COM passed'
    check(log.count(packet) == 3 and log.index(packet) < log.index(b'Monitor request rejected') < log.index(packet, log.index(packet)+1) < log.index(limit) < log.rindex(packet), 'probe')
    for marker, count in [(b'NDR  2.0', 1), (b'Basic console', 3), (b'Monitor request rejected', 1),
                          (b'parser reset unavailable', 3), (b'Marker: row 5, column 10', 3),
                          (b'ADMTST keyboard checks passed', 1), (b'MOUNT -', 1)]:
        check(log.count(marker) == count, repr(marker))
    replay(log)


def run(kit, lab, target, k, w):
    check(target in ('cp', 'rom') and k in (62, 63), 'profile')
    rom = target == 'rom'
    for key in ('CPMSIM_WRITABLE', 'CPMSIM_ROM_START', 'CPMSIM_STACK_TRACE'):
        os.environ.pop(key, None)
    w.mkdir(parents=True)
    arc = kit/('BetterCPM-Banked-1.1-' + ('Standalone' if rom else 'cpmsim') + '.zip')
    digest = hashlib.sha256(arc.read_bytes()).hexdigest()
    check(digest+'  '+arc.name in (root/'docs/releases/BANKED-1.1.sha256').read_text().splitlines(), 'kit')
    with ZipFile(arc) as z:
        raw = z.read(arc.stem+('/Banked-Boot.img' if rom else f'/factory/{k}/drivea.dsk'))
    print(arc.name, k, hashlib.sha256(raw).hexdigest(), flush=True)
    (w/'boot.img').write_bytes(raw[:SIZE])
    (w/'diskdefs').write_text(DISKDEFS)
    fmt = ['-T', 'raw', '-f', 'bettercpm-romwbw', 'boot.img']
    (w/'inventory.txt').write_bytes(subprocess.check_output(['cpmls', *fmt], cwd=w))
    src = Path(__file__).with_name('probe.mac').read_text().replace(
        '        INCLUDE tcap2.inc', (root/'src/utilities/common/tcap2.inc').read_text())
    (w/'qprobe.com').write_bytes(assemble(w, 'z80asm', 'test', src, 256)[0])
    subprocess.run(['cpmcp', *fmt, 'qprobe.com', '0:qprobe.com'], cwd=w, check=True)
    test = ('qprobe', [('KEY?', '\x1b[A'), ('ENDQ1', '')])
    page = [('Press a key', ' '), ('parser reset unavailable', ' ')]
    steps = [('ver /v', f'TPA available: {k}K'), ('rsx list', 'NDR  2[.]0'),
             ('monitor', 'Basic console'), test, ('monitor ansi', 'Monitor request rejected'),
             ('monitor basic', 'Basic console'), ('monitor', 'Basic console'), test,
             ('ansitst', page+[('exercise complete', '')]),
             ('vt52tst', page+[('VT52 erase tests', ' '), ('exercise complete', '')]),
             ('admtst', page+[('Movement:', ' '), ('cursor query unavailable', ' '),
                              ('Keyboard:', 'A:[]'), ('keyboard checks passed', '')]),
             ('help mount', [('Choice', 'q')]), ('path', 'PATH:'),
             ('ted banked.txt', [('TED>', 's\r'), ('BetterCP/M Banked', 'Z'), ('Zetter', '\x0bQ'),
                                 ('Discard changes', 'Y')]), ('type banked.txt', 'BetterCP/M Banked 1[.]1'),
             ('max62' if rom and k == 62 else 'big', '64512' if k == 63 else '62 KiB COM passed'), test]
    if rom:
        (w/'session.ide').write_bytes(ide_header(bytes(SIZE), 16)+(w/'boot.img').read_bytes()+raw[SIZE:])
        with (w/'usb.img').open('wb') as f:
            f.truncate(16*1024**2)
        boot(w, lab, w/'usb.img', steps, selector=HIGH if k == 63 else LOW, timeout=90)
    else:
        (w/'disks/images').mkdir(parents=True)
        (w/'boot.img').replace(w/'disks/drivea.dsk')
        session(lab/'cpmsim', w, steps)
    verify((w/'console.log').read_bytes(), k)
    print('PASS', target, k, 'Banked 1.1 BASIC baseline')


if __name__ == '__main__':
    _, kits, emulators, platform, size, out = sys.argv
    run(Path(kits).resolve(), Path(emulators).resolve(), platform, int(size), Path(out).resolve())
