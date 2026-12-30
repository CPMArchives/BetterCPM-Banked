"""Test alternate RC2014 console selection on a private disk, stopping at firmware."""
import os,sys,shutil,time,hashlib
from pathlib import Path
from importlib import import_module
sys.path.insert(0,str(Path('../../tools').resolve()))
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header
lab=Path(os.environ['DRIVER_LAB'])/'RC2014'
sim=lab/'rc2014-usb'
rom=lab/'RCZ80_std.rom'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
w=Path('runs',sys.argv[1]).resolve()
w.mkdir()
raw=Path('runs/protected/romwbw-63/complete.img').read_bytes()
(w/'private.ide').write_bytes(ide_header(raw)+raw)
cmd=[str(sim),'-b',sys.argv[2],'-c','-R','-f','-r',str(rom),'-i','private.ide']
t=Terminal(sim,w,command=cmd)
try:
    t.expect(r'Boot \[H=Help\]:',210)
    print('Boot selector reached')
finally:
    t.close()
    print(sys.argv[2],len(t.data),'bytes')
    for line in t.data.decode('latin1').splitlines():
        if any(k in line for k in ('ACIA','SIO','CTC','Char ','RCBus','error')):print(repr(line))
