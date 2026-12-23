"""Generate a native installer pair from the exact dual-TPA slice being shipped."""
import binascii
import shutil
import struct
from pathlib import Path
from check_banked_calls import assemble, check

SRC = Path(__file__).resolve().parents[1]/'src/banked'
# Keep existing local startup, directory definitions and format databases.
KEEP = {b'STARTUP SUB', b'SYSTEM  NDR', b'WORK    NDR', b'DISK    FDB',
        b'SUPPDISKFDB', b'SUPPDISKFDF'}


def native_pair(work, image, modern):
    off, entries, limit = (32,1024,2044) if modern else (256,512,2048)
    start = off*512
    rows = image[start:start+32*entries]
    manifest, chunks = bytearray(), []
    for i in range(128 if modern else 0,len(rows),32):
        row = bytearray(rows[i:i+32])
        if row[0] == 229:
            continue
        check(row[0] == 0, 'unexpected non-system distribution file')
        row[0] = int(bytes(row[1:12]) in KEEP)
        for j, block in enumerate(struct.unpack('<8H',row[16:])):
            if block:
                pos = start+4096*block
                chunks.append(image[pos:pos+4096])
                row[16+2*j:18+2*j] = b'\xff\xff'
        manifest.extend(row)
    # Main kernel first, HD1K boot track last. Publish the boot label last.
    kernel = 256 if modern else 0
    for base, length in ([(256,256),(0,32)] if modern else [(0,256)]):
        chunks.extend(image[n*512:(n+8)*512] for n in range(base,base+length,8))
    check(all(len(c)==4096 for c in chunks),'short install block')
    crcs = b''.join(struct.pack('<H',binascii.crc_hqx(c,65535)) for c in chunks)
    params = dict(MODERN=int(modern), DOFF=off, FIRST=entries//128, LIMIT=limit,
                  DEND=0x4000+32*entries, PREFIX=2048 if modern else 0,
                  STRIDE=len(image)//512, LASTHI=8 if modern else 64, KBASE=kernel, COUNT=len(chunks),
                  MLEN=len(manifest), CLEN=len(crcs))
    source = ''.join(f'{k} EQU {v}\n' for k,v in params.items())
    source += (SRC/'romwbw/install.mac').read_text()+'\nTABLE: END\n'
    code, sym = assemble(work,shutil.which('z80asm'),'install',source,256)
    check(sym['TABLE']==256+len(code),'installer origin')
    com = code+manifest+crcs+rows[:128]+image[1024:1536]
    lookup = [binascii.crc_hqx(bytes([n]),0) for n in range(256)]
    com += bytes(c >> 8 for c in lookup)+bytes(c & 255 for c in lookup)
    check(256+len(com)<=0x2000,'installer manifest overflow')
    return {'INSTALL.COM':com, 'BANKED.PAK':b''.join(chunks)}
