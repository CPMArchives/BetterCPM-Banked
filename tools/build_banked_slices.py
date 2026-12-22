"""Pack independent, one-native-drive RomWBW system slices from a dual build."""
import base64
import gzip
import hashlib
from zipfile import ZipFile, ZIP_DEFLATED
import shutil
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from check_banked_calls import assemble, check
from check_banked_hbios_62k import ROOT, catalogue, usb_io
from fixtures.hbios103.bind import splice
from romwbw_media import SIZE, DIRECTORY

SRC = ROOT/'src/banked/romwbw'


def service(w, modern):
    src = (SRC/'volumes.mac').read_text()
    for name in ('drive-store','ram-disk','volume-sector','volume-cache','fat-host'):
        src = src.replace('; @'+name+'@', (SRC/(name+'.inc')).read_text())
    # As on linear cpmsim, only one native device exists. Keep D/E as
    # floppies and assign the other devices empty virtual hard disks.
    src = src.replace('        CP 3\n        JR Z,VIRT', '''        OR A
        JR Z,DEFAULT
        LD (IX+0),6
        LD (IX+2),0
        CP 3
        JR Z,VIRT''')
    src = splice(src, 'UNIQUE: LD A,(INFO+1)', 'BADSL:', '''UNIQUE: LD A,(INFO+1)
        OR C
        RET Z''')
    if modern:
        src = splice(src,'SLICE:  LD C,2','BUSY:',(SRC/'slice-native.inc').read_text())
    else:
        src = src.replace('SLICE:  LD C,2','''SLICE:  LD A,(IX+1)
        OR A
        JP NZ,FAIL
        LD C,2''')
    code, _ = assemble(w,shutil.which('z80asm'),'volumes',src,0x2000)
    check(len(code)<=8192 and not any(code[3968:6400]),'volume service overflow')
    return code


def reader(w, modern):
    src = usb_io((SRC/'io.mac').read_text())
    src = splice(src,'        LD HL,(LIMIT)\n        LD BC,(BASE)','READY:  LD (ONLINE)', '''        XOR A
IDENT:  LD (IX+0),A
        INC IX
        INC A
        CP 16
        JR NZ,IDENT''')
    if modern:
        # HD1K has 32 reserved sectors. SLICE also checks BANKED.SYS.
        src = splice(src, 'RESERVED:', 'DENY:', '''RESERVED: LD A,H
        OR A
        JR NZ,VALID
        LD A,L
        CP 32
        JR C,DENY
VALID:  LD A,1
        JR ALLOW''')
    code,sy = assemble(w,shutil.which('z80asm'),'io',src,0x7800)
    check(len(code)<=768 and code[0x78:0x7b]==bytes.fromhex('114000'), 'raw reader ABI')
    return code


def modern_files(old, kernel):
    # Directory begins at sector 32. Blocks 28..59 occupy sectors 256..511.
    raw = bytearray(b'\xe5'*(8<<20))
    raw[:32*512] = kernel[:32*512]
    raw[256*512:512*512] = kernel
    for n in range(4):
        pos = 32*512+n*32
        raw[pos:pos+32] = struct.pack('<12s4B8H',b'\0BANKED  \xd3\xd9S',2*n+1,0,0,128,
                                        *range(28+n*8,36+n*8))
    for n in range(512):
        oldpos = DIRECTORY+n*32
        row = bytearray(old[oldpos:oldpos+32])
        if row[0]==229:
            continue
        check(row[0]==0, 'unexpected user area')
        for slot in range(16,32,2):
            block, = struct.unpack_from('<H',row,slot)
            if block:
                dest = block+56
                check(60<=dest<=2043,'block overflow')
                struct.pack_into('<H',row,slot,dest)
                start = DIRECTORY+block*4096
                offset = 32*512+dest*4096
                raw[offset:offset+4096] = old[start:start+4096]
        pos = 32*512+128+n*32
        raw[pos:pos+32] = row
    return raw


def pack(w, old, modern):
    kernel = bytearray(old[:DIRECTORY])
    io = reader(w,modern)
    kernel[4096:4864] = io.ljust(768,b'\0')
    code = service(w,modern)
    kernel[5632:9600] = code[:3968]
    kernel[12032:13824] = code[6400:].ljust(1792,b'\0')
    if modern:
        kernel[9728:9856] = catalogue(reference='HD1K')
    # Preserve the selector's fixed offsets. Replace only the classic
    # base calculation and MBR refusal after the first stage validates them.
    boot = kernel[1536:2048]
    a = boot.index(bytes.fromhex('210000110000010041'))
    b = boot.index(bytes.fromhex('22c411ed53c611'))
    load = bytes.fromhex('2a0082ed5b028201') + struct.pack('<H',16128 if modern else 16640)
    boot[a:b] = load.ljust(b-a,b'\0')
    a = boot.index(bytes.fromhex('2afe911155aab7ed52ca'))
    check(boot[a+12]==0x3a and boot[510:]==b'\0\0', 'second stage ABI')
    boot[a:a+12] = bytes(12)
    mark = 0xbc01+modern
    struct.pack_into('<H',boot,510,mark)
    kernel[2560:3072] = boot
    raw = modern_files(old,kernel) if modern else kernel+old[DIRECTORY:]
    src = f'MODERN EQU {int(modern)}\nPREFIX EQU {2048 if modern else 0}\nSTRIDE EQU {16384 if modern else 16640}\nMARK EQU {mark}\n'
    entry,_ = assemble(w,shutil.which('z80asm'),'entry',src+(SRC/'slice-entry.mac').read_text(),0x8000)
    if modern:
        entry += raw[16384:16512]
    check(len(entry)<=512,'first stage overflow')
    raw[1536:2048] = entry.ljust(512,b'\0')
    check(len(raw)==(8388608 if modern else SIZE),'wrong slice size')
    return raw


def export(folder):
    with (folder/'Banked-Boot.img').open('rb') as f:
        old = f.read(SIZE)
    template=(ROOT/'tools/fixtures/hbios103/install.html').read_text()
    files={}
    with TemporaryDirectory() as d:
        for modern,name in enumerate(('hd512','hd1k')):
            data = pack(Path(d),old,modern)
            with (folder/(name+'_banked.img')).open('xb') as f:
                f.write(data)
            files[name+'_banked.img']=data
            encoded=base64.b64encode(gzip.compress(data,mtime=0)).decode('ascii')
            template=template.replace('@@'+name.upper()+'@@',encoded)
    files['Install-Banked.html']=template.encode()
    files['README.txt']=(ROOT/'docs/user/INSTALL-SLICES.md').read_bytes()
    files['SHA256SUMS']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
                               for name,data in files.items()).encode()
    with ZipFile(folder/'BetterCPM-Banked-Slice-Preview.zip','x',ZIP_DEFLATED) as z:
        for name,data in files.items():
            z.writestr(name,data)


if __name__=='__main__':
    import sys
    export(Path(sys.argv[1]))
