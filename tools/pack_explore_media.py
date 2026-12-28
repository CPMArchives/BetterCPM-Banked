"""Build the Explore disks from cpmsim 1.3.1 and the Banked 1.3.1 RC2014 63K HD512 build."""
import gzip, hashlib, sys
from pathlib import Path
from zipfile import ZipFile

live = Path(__file__).resolve().parents[1]/'website/live'
kit, source, stat_disk = map(Path, sys.argv[1:])
with ZipFile(kit) as archive:
    mms = archive.read(kit.stem+'/factory/mms/drivea.dsk')
rom = source.read_bytes()
# Retain the expanded STAT for the RAM accounting examples.
from tempfile import TemporaryDirectory
from romwbw_media import DISKDEFS
import subprocess
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    (work/'diskdefs').write_text(DISKDEFS)
    (work/'old').write_bytes(stat_disk.read_bytes())
    (work/'new').write_bytes(mms)
    for tool,args in [('cpmcp',['old','0:stat.com','stat.com']), ('cpmrm',['new','0:stat.com']), ('cpmcp',['new','stat.com','0:stat.com'])]:
        subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw',*args],cwd=work,check=True)
    mms = (work/'new').read_bytes()
if hashlib.sha256(mms).hexdigest() != 'd9e5256b31713e58ba68a336bfe89b856e3b5594fb9cec919f7c374aa719ab90':
    raise ValueError('Expected the 1.3.1 demo disk with updated STAT')
if hashlib.sha256(rom).hexdigest() != '753991c79e8ab553fffa2d413049c5510ae1d1025c82a28ab0a07d2cde39959a':
    raise ValueError('Expected 1.3.1 RC2014 plain 63K hd512 slice')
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
    (live/f'banked-1.3.1-{name}.bin').write_bytes(gzip.compress(data,mtime=0))
    (live/f'banked-1.3.1-{name}.raw').write_bytes(data.rstrip(b'\xe5'))
