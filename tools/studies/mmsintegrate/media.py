"""Derive the IDE fixture from the official standalone release, in a fresh lab."""
from pathlib import Path
from hashlib import sha256
from check_banked_hbios_62k import ide_header
import os
lab=Path(os.environ['LAB'])
raw=(lab/'BetterCPM-Banked-1.1-Standalone/Banked-Boot.img').read_bytes()
disk=ide_header(raw[:8519680],16)+raw
assert sha256(disk).hexdigest()=='b432da306c56dd50de4365fa2ec1c3f1153b7871361f98a63fa64eb205957436'
with (lab/'Banked-USB.ide').open('xb') as f:
 f.write(disk)
with (lab/'Banked-USB.img').open('xb') as f:
 f.truncate(529530880)
