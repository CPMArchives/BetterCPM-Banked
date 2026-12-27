"""Build the Explore disks from cpmsim 1.3 and the Banked 1.3 RC2014 63K HD512 build."""
import gzip, hashlib, sys
from pathlib import Path
from zipfile import ZipFile

live = Path(__file__).resolve().parents[1]/'website/live'
kit, source = map(Path, sys.argv[1:])
with ZipFile(kit) as archive:
    mms = archive.read(kit.stem+'/factory/mms/drivea.dsk')
rom = source.read_bytes()
if hashlib.sha256(mms).hexdigest() != '40416e0da7a0dc5737cedfafe1dbd09827f6899072e0af6443b2f71a80e34cfe':
    raise ValueError('Expected the cpmsim 1.3 MMS factory disk with the STAT memory summary')
if hashlib.sha256(rom).hexdigest() != '0384878b6415b1f4edc7d7cfb18f439e5face476353e1d48b88b25ecb29ff139':
    raise ValueError('Expected 1.3 RC2014 plain 63K hd512 slice')
# Copy only the storage demo files. Repack allocation blocks after the
# HD512 system tracks and four directory blocks. Preserve the entry flags.
demo = bytearray([229])*len(rom)
base = 131072
demo[:base] = rom[:base]
keep = set('ASSIGN PIP BANKED DIR INFO MOUNT NDR PATH RSX STARTUP STAT SUBMIT SYSTEM VER TYPE CONFIG DISK'.split())
block = 4
for i in range(base,base+16384,32):
    entry = bytearray(rom[i:i+32])
    if entry[0] or bytes(c&127 for c in entry[1:9]).decode().rstrip() not in keep:
        continue
    for j in range(16,32,2):
        old = int.from_bytes(entry[j:j+2],'little')
        if not old:
            continue
        start, target = base+old*4096, base+block*4096
        demo[target:target+4096] = rom[start:start+4096]
        entry[j:j+2] = block.to_bytes(2,'little')
        block += 1
    demo[i:i+32] = entry
for name, data in [('mms',mms), ('rom',demo)]:
    print(name, hashlib.sha256(data).hexdigest())
    (live/f'banked-1.3-{name}.bin').write_bytes(gzip.compress(data,mtime=0))
    (live/f'banked-1.3-{name}.raw').write_bytes(data.rstrip(b'\xe5'))
