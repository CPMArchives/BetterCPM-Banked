"""Pack independent, multi-slice RomWBW system slices from a dual build."""
import base64
import gzip
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED
import shutil
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from check_banked_calls import assemble, check
from check_banked_hbios_62k import ROOT, catalogue, usb_io
from fixtures.hbios103.bind import splice
from banked_install import native_pair
from romwbw_media import SIZE, DIRECTORY

SRC = ROOT/'src/banked/romwbw'


def loader_workspace(symbols):
    """Bound fixed work areas by their neighbours in the assembled bank."""
    areas = [
        ('RAMCAT', 128), ('CAT', 256), ('CACHE', 16*128),
        ('upper code slot', 0x700), ('allocation / replay', 4096),
        ('MAPS', 16*512), ('STATE', 16*128), ('LINKS', 16*4),
        ('PINS', 16), ('FTEMP', symbols['FWANT']+2-symbols['FTEMP']),
        ('BUF1', 512), ('BUF2', 512), ('UNITS', 72),
        ('HTRY', symbols['HNATIVE']+1-symbols['HTRY']),
        ('FAT contexts', 16*16), ('stack reserve', 384)]
    fixed = {'upper code slot': 0x3900, 'allocation / replay': 0x4000,
             'FAT contexts': 0x7d80, 'stack reserve': 0x7e80}
    start = {**symbols, **fixed}
    check(start['RAMCAT'] == 0x2f80, 'loader catalogue boundary changed')
    result = {}
    for i, (name, length) in enumerate(areas):
        base = start[name]
        limit = start[areas[i+1][0]] if i+1 < len(areas) else 0x8000
        check(0 < length <= limit-base, f'loader workspace collision at {name}')
        result[name] = dict(start=base, end_exclusive=base+length,
                            gap_after=limit-base-length)
    return result


def service(w, modern, *, engineering=False):
    src = (SRC/'volumes.mac').read_text()
    for name in ('drive-store','ram-disk','volume-sector','volume-cache','fat-host'):
        src = src.replace('; @'+name+'@', (SRC/(name+'.inc')).read_text())
    src = (f'ENGINE EQU {int(engineering)}\nMODERN EQU {int(modern)}\nPREFIX EQU {2048 if modern else 0}\n'
           f'STRIDE EQU {16384 if modern else 16640}\nLASTHI EQU {8 if modern else 64}\n' + src)
    src = src.replace('COMBO EQU 0','COMBO EQU 1')
    src = src.replace('; @slice-native@', (SRC/'slice-native.inc').read_text())
    src = src.replace('; @slice-scan@', (SRC/'slice-scan.inc').read_text())
    code, symbols = assemble(w,shutil.which('z80asm'),'volumes',src,0x2000)
    offset = symbols['ROMCAT']-0x2000
    check(0 <= offset <= 3968-128 and not any(code[offset:offset+128]),'ROM geometry overlaps code')
    code = code[:offset]+catalogue(reference='ROM384')+code[offset+128:]
    check(len(code)<=8192 and not any(code[3968:4352]),'volume service overflow')
    # Use the actual end label. Counting trailing zeros would silently
    # reclaim initialized variables or zero-valued instruction operands.
    usage = {}
    profile = ('hd1k' if modern else 'hd512') + ('-lab' if engineering else '')
    for name, base, end, limit in [('lower', 0x2000, symbols['VLOWEND'], 0x2f80),
                                   ('cold_scan', symbols['NSCAN'], symbols['NEND'], 0x3900),
                                   ('upper', 0x3900, 0x2000+len(code), 0x4000)]:
        check(base <= end <= limit, f'{profile} {name} loader overflow')
        usage[name] = dict(start=base, end_exclusive=end, capacity=limit-base,
                           used=end-base, free=limit-end)
        print(f'{profile} loader {name}: {end-base}/{limit-base} bytes, '
              f'{limit-end} free' + (' (low space)' if limit-end < 64 else ''))
    check(symbols['NSCAN'] == symbols['CACHE'] == 0x3100 and
          not any(code[symbols['NEND']-0x2000:6400]), 'cold scan outside row cache')
    usage['workspace'] = loader_workspace(symbols)
    (w/'loader-budget.json').write_text(json.dumps(usage))
    return code


def reader(w, modern):
    src = usb_io((SRC/'io.mac').read_text()).replace('CP 30\n        JP NC,REJECT','CP 32\n        JP NC,REJECT')
    # COMBO resolves native slices in the loader. Only raw boot I/O
    # still needs BASE. Reserve 7AD8..7AFB for the 62K sector remapper.
    src = splice(src,'DRIVE:  LD C,L','NATIVE: LD DE,(BASE)', '''DRIVE:  POP HL
        JR INVALID
RAWSEL:''')
    src = splice(src,'ADVANCE: LD A,C','INVALID: LD A,1','ADVANCE: JR SEEK')
    src = src.replace('DIRECT: POP BC','''        CP 1                    ; MD1 is read only, including direct BIOS calls
        JR NZ,DIRECT
        LD A,(CMD)
        CP 013H
        LD A,1
        JR Z,DIRECT
        POP BC
        JP INVALID
DIRECT: POP BC''')
    src = src.replace('        DJNZ INITONE', '''        DJNZ INITONE
        ; The published device types at 7B00h follow logical drive order.
        ; Keep the physical write protection separate from the BDOS soft mask.
        LD HL,07B0FH
        LD DE,0
        LD B,16
ROMMASK:LD A,(HL)
        XOR 4
        SUB 1
        RL E
        RL D
        DEC L
        DJNZ ROMMASK
        LD (07AFCH),DE''')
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
    check(len(code)<=0x2d8 and code[0x78:0x7b]==bytes.fromhex('114000'), 'raw reader ABI')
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
    kernel[9984:13824] = code[4352:].ljust(3840,b'\0')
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
        old = bytearray(f.read(SIZE))
    from banked_release_media import combo_startup
    combo_startup(old,DIRECTORY)
    template=(ROOT/'tools/fixtures/hbios103/install.html').read_text()
    files={}
    budgets={}
    with TemporaryDirectory() as d:
        for modern,name in enumerate(('hd512','hd1k')):
            data = pack(Path(d),old,modern)
            budgets[name]=json.loads((Path(d)/"loader-budget.json").read_text())
            with (folder/(name+'_banked.img')).open('xb') as f:
                f.write(data)
            files[name+'_banked.img']=data
            native = folder/name
            native.mkdir()
            for filename, payload in native_pair(Path(d), data, modern).items():
                (native/filename).write_bytes(payload)
                files[name+'/'+filename] = payload
            encoded=base64.b64encode(gzip.compress(data,mtime=0)).decode('ascii')
            template=template.replace('@@'+name.upper()+'@@',encoded)
    (folder/'loader-budget.json').write_text(json.dumps(budgets, indent=2)+'\n')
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
