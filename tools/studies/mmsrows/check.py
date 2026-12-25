"""Run after the parent integration checker, in a generated study directory."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys

from check_banked_calls import ROOT
from fdf_format import select_fdf

assert __debug__
platform, variant = sys.argv[1:]
base = Path('boot-study-' + platform + '63')
log = base.with_suffix('.log').read_bytes()
assert log.count(b'ROW PASS') == 5 and b'ROW FAIL' not in log
assert log.count(b'FDF PASS') == log.count(b'Both lines returned.') == 4
assert b'FDF FAIL' not in log
code = Path('fdf.bin').read_bytes()
start, size = (512, 455) if variant == 'direct' else (256, 651)
assert len(code) == 1024 - start and code[size:] == bytes([165]) * (len(code)-size)
print(platform, variant, 'FDF reservation', len(code), 'SHA256', sha256(code).hexdigest())
print('boot and guest intervals: marker T-states reads writes low high')
times = []
checks = []
for line in base.with_suffix('.trace').read_text().splitlines():
    tag, ticks, reads, writes, lo, hi = line.split()
    if tag == '204':
        print(line)
    if tag == '202' and int(lo, 16) < 1024:
        assert int(lo, 16) == start
        print(line)
        if hi == '1fff':
            checks.append('install')
        else:
            assert int(hi, 16) < start + size
            if int(ticks) > 1000000:
                times.append(int(ticks))
                checks.append('image')
            else:
                checks.append('row')
assert checks == ['install','row','row','row','image','image',
                  'install','row','row','image','image']
assert len(set(times)) == 1
fmt = select_fdf(ROOT / 'metadata/DISK.FDF', 'MMF055')
other = replace(fmt, sector_ids=tuple(i-1 for i in fmt.sector_ids))
assert fmt.raw_record_map() == other.raw_record_map()
assert fmt.binding(1) != other.binding(1)
print('Confirmed identical record order for distinct one- and zero-based ID lists')
print('PASS', platform, variant)
