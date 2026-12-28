"""Boot a disposable IMSAI FIF disk and verify banked DMA and exact media changes."""
import argparse
import tempfile
from pathlib import Path

from check_banked_calls import assemble, check
from test_imsai_system import Terminal

SRC = Path(__file__).resolve().parents[1] / 'src'
TRACK = 26 * 128


def pattern(start, end, bank=0):
    return bytes((i >> 8) ^ (i & 255) ^ (bank if i < 0xc000 else 0)
                 for i in range(start, end))


def run(work, simulator, kib, corrupt):
    limit = 256 + kib * 1024
    page = f'0{limit >> 8:02X}H'
    source = (SRC/'banked/imsai/fif-probe.mac').read_text()
    source = f'TOP EQU {limit}\n' + source
    probe, _ = assemble(work, 'z80asm', 'probe', source, limit)
    count = (len(probe)+127)//128
    check(limit+count*128 <= 0xff00, 'probe encroaches on stack')
    boot = (SRC/'platform/imsai/boot.mac').read_text()
    for old, new in [('0,010H', '0,'+page), ('LD D,4', f'LD D,{count}'),
                     ('JP 01000H', f'JP 0{limit:04X}H')]:
        check(boot.count(old) == 1, 'bootstrap changed')
        boot = boot.replace(old, new)
    sector, _ = assemble(work, 'z80asm', 'boot', boot, 0)
    check(len(sector) == 128, 'boot sector')
    disk = bytearray([229]) * (77 * TRACK)
    disk[:128] = sector
    disk[512:512+len(probe)] = probe
    disk[TRACK:TRACK+limit-256] = pattern(256, limit)
    if corrupt:
        disk[TRACK+0xbfff-256] ^= 1
    disks = work/'disks'
    disks.mkdir()
    (disks/'disk.map').write_text('drivea.dsk\n#\n#\n#\n')
    image = disks/'drivea.dsk'
    image.write_bytes(disk)
    (work/'system.conf').write_text(
        'sio1a_baud_rate 0\nsio1a_upper_case 0\nsio1a_strip_parity 0\n'
        'sio1a_drop_nulls 0\n[MEMORY 1]\nram 0,256\n'
        'rom 0xd8,8,mpu-a-rom.hex\nboot 0xd800\n')
    terminal = Terminal(simulator, work)
    try:
        result = terminal.expect('B!|PASS', 10)
        check(result == ('B!' if corrupt else 'PASS'), 'wrong diagnostic result')
    finally:
        terminal.close()
    if not corrupt:
        for bank in range(8):
            for n, addr in enumerate((0x200, 0xbfc0, limit-128)):
                pos = (30+bank)*TRACK + n*128
                disk[pos:pos+128] = pattern(addr, addr+128, bank)
    check(image.read_bytes() == disk, 'unexpected disk contents')
    print(kib, 'KiB', len(probe), 'bytes of test code/data',
          'corruption detected' if corrupt else '8 banks PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('simulator', type=Path)
    args = parser.parse_args()
    for size in (63, 62):
        for negative in (False, True):
            with tempfile.TemporaryDirectory() as tmp:
                run(Path(tmp), args.simulator.resolve(), size, negative)
