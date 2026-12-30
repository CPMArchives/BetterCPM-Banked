"""Observe the same serial burst at the RomWBW selector, before booting any OS."""
import os
import select
from pathlib import Path
import sys
import time
import hashlib

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from test_romwbw_system import Terminal
if not __debug__:
    raise SystemExit('Assertions required')
rom = Path(os.environ['DRIVER_LAB']).resolve()/'RC2014/RCZ80_std.rom'
assert hashlib.sha256(rom.read_bytes()).hexdigest() == 'd05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
sim = Path(os.environ['DRIVER_FAULT_SIM']).resolve()
work = Path(sys.argv[1]).resolve()
work.mkdir()
# No writable OS disk is attached. Only the ROM monitor receives the burst.
t = Terminal(sim,work,command=[str(sim),'-b','-s','-c','-R','-f','-r',str(rom)])
try:
    t.expect(r'Boot \[H=Help\]:',300)
    start = len(t.data)
    os.write(t.master,b'RS\x03')
    until = time.monotonic()+6
    while time.monotonic()<until:
        if select.select([t.master],[],[],.1)[0]:
            chunk = os.read(t.master,65536)
            assert chunk
            t.data.extend(chunk)
    print('After burst',repr(t.data[start:start+140]))
    print('BAD INT count',t.data.count(b'BAD INT'))
    trace = work/'overrun'
    print('Receive overrun',trace.read_text().strip() if trace.exists() else 'none')
finally:
    t.close()
