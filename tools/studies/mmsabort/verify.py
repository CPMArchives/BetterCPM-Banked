"""Check the monitor output as well as the guest assertions, from the guest directory."""
import sys
from pathlib import Path

assert __debug__
tag = 'boot-study-' + sys.argv[1] + '63'
log = Path(tag+'.log').read_bytes()
assert log.count(b'MMS PASS') == 6 and b'MMS FAIL' not in log
assert log.count(b'PASS 64512 through FCFFh') == 2
assert b'64512 bytes' in log
trace = Path(tag+'.trace').read_text().splitlines()
events = [s for s in trace if s.split()[0] in {'239','240','241','242'}]
assert [int(s.split()[0]) for s in events] == [240,241,242,240,239,241,242]*2
print(tag, 'verified')
for line in events:
    print(line)
