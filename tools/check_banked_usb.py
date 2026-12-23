"""RC2014 CH375 + independent FAT32 USB device. Lab profile only."""
import argparse
import json
from contextlib import contextmanager, ExitStack
from pathlib import Path
import os
import shutil
import struct
import subprocess
import time
from tempfile import TemporaryDirectory

from check_banked_hbios_62k import (PROMPT, Terminal, check,
                                    link, build_disk, ide_header, SIZE, digest)
from check_banked_fat32 import volume, FULL, DATA, SECTORS

START = 2048
KIT = '6d2893fb50831e3beb3d12e573b40da835336c119cfd0e51f681af48bb086300'


def build(work, kit, dest, budget=None):
    check(digest(kit/'disks/800/drivea.dsk') == KIT, 'expected Banked 1.0.3')
    report = link(work, kit, usb=True)
    raw = bytearray(build_disk(work, kit, usb=True))
    raw[4096+30] = 16
    with dest.open('xb') as f:
        f.write(ide_header(raw,16))
        f.write(raw)
        for _ in range(15):
            f.write(bytes([229])*SIZE)
    if budget:
        # Component slots can overlap at different boot phases. Report
        # each linked limit individually, never sum them as available RAM.
        slots = {}
        for name, part in report['components'].items():
            if 'capacity' in part:
                slots[name] = dict(used=part['size'], capacity=part['capacity'],
                                   free=part['capacity']-part['size'])
        budget.write_text(json.dumps(dict(tpa=report['common']-256,
            memory=report['memory'], components=slots,
            loader=json.loads((work/'loader-budget.json').read_text()))))
    print('IDE ready, TPA', report['common']-256, flush=True)


def library(work, source, dest):
    from check_banked_hbios_62k import catalogue
    table = bytes(catalogue())
    sizes = {struct.unpack_from('<I',table,i+8)[0] for i in range(0,len(table),128)}
    fat, used = volume(work,source,start=START,sizes=sizes)
    mbr = bytearray(512)
    struct.pack_into('<B3sB3sII',mbr,446,0,b'\xfe\xff\xff',12,b'\xfe\xff\xff',START,SECTORS)
    mbr[510:] = b'\x55\xaa'
    with dest.open('xb') as f, fat.open('rb') as src:
        f.truncate((START+SECTORS)*512)
        f.write(mbr)
        f.seek(START*512)
        f.write(src.read(DATA*512))
        for n in sorted(used):
            pos = DATA*512+(n-2)*8192
            src.seek(pos)
            f.seek(START*512+pos)
            f.write(src.read(8192))


def boot(work, lab, usb, actions, *, timeout=25, sd=None, selector=None, boot_unit=2):
    rc = lab/'rc2014-usb'
    os.environ['RC2014_USB0'] = str(usb)
    cmd = [str(rc),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i','session.ide']
    if sd:
        cmd.extend(['-S', str(sd)])
    term = Terminal(rc,work,command=cmd)
    try:
        term.expect(r'Disk 5 +CHUSB0: +USB Drive +[0-9]+[MG]B,LBA',15)
        term.expect(r'Boot \[H=Help\]:')
        time.sleep(.4)
        for char in str(boot_unit).encode('ascii'):
            os.write(term.master, bytes([char]))
            time.sleep(.16)
        os.write(term.master,bytes([13]))
        if selector:
            key, banner = selector
            term.expect('Enter = auto', 30)
            os.write(term.master, key)
            term.expect(banner, 30)
        term.expect(PROMPT,max(60, timeout))
        after_startup = digest(work/'session.ide')
        for line,marker in actions:
            print(line,flush=True)
            term.type_command(line)
            if callable(marker):
                marker(term)
            elif isinstance(marker,list):
                for pattern,keys in marker:
                    term.expect(pattern,timeout)
                    for byte in keys.encode('ascii'):
                        os.write(term.master,bytes([byte]))
                        time.sleep(.12)
            else:
                term.expect(marker,timeout)
            term.expect(r'\r[A-P]0(?: \[ROOT\])?> _ \r[A-P]0(?: \[ROOT\])?> ',max(40,timeout))
        return after_startup
    finally:
        term.close()
        with (work/'console.log').open('ab') as log:
            log.write(term.data)


def read_image(f, filename):
    """Independently follow the FAT and reassemble the fragmented image."""
    def get(offset,count):
        f.seek(offset)
        return f.read(count)
    base = struct.unpack('<I',get(454,4))[0]*512
    bpb = get(base,512)
    bps,spc,reserved,copies = struct.unpack_from('<HBHB',bpb,11)
    fat_size = struct.unpack_from('<I',bpb,36)[0]
    data = base+(reserved+copies*fat_size)*bps
    def chain(n):
        seen = set()
        while 2 <= n < 0xffffff8:
            check(n not in seen and len(seen)<64, 'bad cluster chain')
            seen.add(n)
            yield data+(n-2)*bps*spc
            n = struct.unpack('<I',get(base+reserved*bps+n*4,4))[0] & 0xfffffff
    n = struct.unpack_from('<I',bpb,44)[0]
    for name in [b'SIGM       ',filename]:
        buf = b''.join(get(offset,bps*spc) for offset in chain(n))
        row = next(buf[i:i+32] for i in range(0,len(buf),32) if buf[i:i+11]==name)
        n = (int.from_bytes(row[20:22],'little')<<16)+int.from_bytes(row[26:28],'little')
    check(int.from_bytes(row[28:32],'little')==FULL,'wrong file size')
    offsets = list(chain(n))
    check(len(offsets)==32 and any(b<a for a,b in zip(offsets,offsets[1:])), 'not fragmented')
    return b''.join(get(offset,bps*spc) for offset in offsets)[:FULL],offsets


# Independently decode IBM 3740 record order, directory and allocation.
def ibm_logical(raw):
    return b''.join(raw[p:p+128] for track in range(77) for sector in range(26)
                    for p in [128*(track*26+(sector*6)%26+sector//13)])


def extract_ibm(raw, name, records=96):
    """Decode ordinary user-0 files from the known IBM 3740 test images."""
    area = ibm_logical(raw)[2*26*128:]
    entries = [area[p:p+32] for p in range(0,2048,32)
               if area[p]==0 and area[p+1:p+12]==name]
    entries.sort(key=lambda row: row[12])
    check(len(entries)==(records+127)//128, 'wrong IBM extent count')
    blocks = []
    for extent, row in enumerate(entries):
        count = min(128, records - extent*128)
        check(row[12]==extent and row[15]==count, 'wrong IBM extent')
        blocks.extend(row[16:16+(count+7)//8])
    check(len(set(blocks))==len(blocks) and min(blocks)>=2 and max(blocks)<=242,
          'IBM allocation')
    return b''.join(area[k*1024:(k+1)*1024] for k in blocks)[:records*128]


def verify(work,lab,usb,disk):
    from romwbw_media import DISKDEFS
    with usb.open('rb') as f:
        image,offsets = read_image(f,b'WORK    DSK')
        src,_ = read_image(f,b'SIGMV104DSK')
        check(src == (lab/'SIGM/SIGMV104.DSK').read_bytes().ljust(FULL,b'\xe5'),'source modified')
        # Reconstruct the initial whole partition by replacing just WORK.DSK
        # with its original bytes. This includes file slack and both FATs.
        with (work/'library.fat').open('rb') as old:
            f.seek(START*512)
            for base in range(START*512,usb.stat().st_size,1048576):
                chunk = bytearray(f.read(1048576))
                for k,pos in enumerate(offsets):
                    length = min(8192,FULL-8192*k)
                    left,right = max(base,pos),min(base+len(chunk),pos+length)
                    if left<right:
                        chunk[left-base:right-base] = bytes([229])*(right-left)
                check(chunk == old.read(len(chunk)), 'bytes outside WORK.DSK changed')
    expected = extract_ibm(src,b'ZCPR2   IDX')
    copied = extract_ibm(image,b'CHECK   IDX')
    (work/'diskdefs').write_text(DISKDEFS)
    with disk.open('rb') as f:
        f.seek(1024+15*SIZE)
        (work/'back.img').write_bytes(f.read(SIZE))
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','back.img',
                    '0:back.idx','back.idx'],cwd=work,check=True)
    check(len(expected)==12288 and expected==copied==(work/'back.idx').read_bytes(),
          'PIP byte comparison')
    print('PASS USB0 FAT32, two simultaneous images, cold boot, 62 KiB TPA')
    print('PASS only WORK.DSK changed, 12288 bytes matched',digest(work/'back.idx'))


def exercise(work,lab):
    source = work/'source'
    source.mkdir()
    shutil.copyfile(lab/'SIGM/SIGMV104.DSK',source/'SIGMV104.DSK')
    (source/'WORK.DSK').write_bytes(bytes([229])*FULL)
    disk = work/'session.ide'
    shutil.copyfile(lab/'Banked-USB.ide',disk)
    usb = work/'usb.img'
    library(work,source,usb)
    with usb.open('rb') as f:
        prefix = f.read(START*512)
    baseline = boot(work,lab,usb,[
        ('mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'),
        ('dir d:', 'CATALOG +104'),
        ('mount e: usb0:/sigm/work.dsk','mounted read/write'),
        ('mount e: usb0:/sigm/sigmv104.dsk','Assignment unchanged'),
        ('mount e: usb0:/sigm/missing.dsk','Assignment unchanged'),
        ('config /show', 'E: +IBM3740 +250 KiB +USB0 +/SIGM/WORK.DSK'),
        ('big','62 KiB COM passed'),
        ('pip e:check.idx=d:zcpr2.idx[O]',''),
        ('dir e:', 'CHECK +IDX'),
        ('dup /format e:', [(r'Format E: USB0:/SIGM/WORK\.DSK',''),
                           ('Type Y to confirm','N'),('Cancelled','')]),
        ('mount e: /u','Image offline'),
        ('mount d: /u','Image offline'),
    ])
    check(digest(disk)==baseline, 'IDE changed after startup during USB copy')
    boot(work,lab,usb,[
        ('mount d: usb0:/sigm/work.dsk','mounted read/write'),
        ('dir d:', 'CHECK +IDX'),
        ('pip p:back.idx=d:check.idx[O]',''),
        ('big','62 KiB COM passed'),
    ])


    with usb.open('rb') as f:
        check(f.read(START*512)==prefix,'USB partition table changed')
    verify(work,lab,usb,disk)


def add_pin_probe(w, fixture='alias-pin.mac'):
    """Modify only slice 0 of the disposable test session."""
    from check_banked_calls import assemble
    from romwbw_media import DISKDEFS
    source = Path(__file__).parent/'fixtures/hbios103'/fixture
    (w/'diskdefs').write_text(DISKDEFS)
    (w/'pin.com').write_bytes(assemble(w,shutil.which('z80asm'),'pin',source.read_text(),256)[0])
    with (w/'session.ide').open('r+b') as disk:
        disk.seek(1024)
        (w/'boot.img').write_bytes(disk.read(SIZE))
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img','pin.com','0:pin.com'],
                       cwd=w,check=True)
        disk.seek(1024)
        disk.write((w/'boot.img').read_bytes())


def runtime(w,lab,*,exchange=False):
    src=w/'source'
    src.mkdir()
    for k,n in [('KAY',400),('MM',800)]:
        (src/(k+'.DSK')).write_bytes(bytes([229])*n*1024)
    usb=w/'usb'
    library(w,src,usb)
    shutil.copy(lab/'Banked-USB.ide',w/'session.ide')
    ready = r'Your choice: \[ \]\x08\x08'
    if exchange:
        boot(w,lab,usb,[
            ('config',[(ready,'C'),('Physical device','04\r'),(ready,'-'),
                       ('Remove which','E'),(ready,'\x03'),
                       ('04: +E +HOST +Virtual floppy DSDD 80T +IBM',''),
                       ('Physical device','04\r'),(ready,'-'),('Remove which','E'),
                       (ready,'S'),('04: +-- +HOST +Virtual floppy DSDD 80T +--',''),
                       ('Physical device','X\r'),('Entries: 114','Q\r')]),
            ('config /bind d 3 mmf046','Drive changed'),
            ('config /bind e 3 mmi008','Drive changed'),
            ('config',[(ready,'C'),('00: +A +IDE0 +Fixed slice 0 +HD512',''),
                       (r'03: +D +HOST +Virtual floppy DSDD 80T +Kaypro 2X, 4, & 10\r+\n {5}E {38}MM 80T DS DATA',''),
                       ('Physical device','\x03'),(ready,'\x03')]),
            ('mount d: usb0:/sigm/kay.dsk','mounted read/write'),
            ('pip d:kay.com=a:ver.com[O]',''),
            ('mount e: usb0:/sigm/mm.dsk','mounted read/write'),
            ('dir e:','NO FILE'),
            ('pip e:mm.com=a:ver.com[O]',''),
            ('mount d: usb0:/sigm/kay.dsk','mounted read/write'),
            ('dir d:','KAY +COM'),
            ('mount e: usb0:/sigm/mm.dsk','mounted read/write'),
            ('dir e:','MM +COM'),
            ('config /show','Media active on E'),
            ('big','62 KiB COM passed')])
        return
    add_pin_probe(w)
    boot(w,lab,usb,[
        ('config',[('Your choice','C'),('Physical device','\x03'),
                   ('Your choice','C'),('Physical device','1\x03'),
                   ('Your choice','C'),('Physical device','\r'),(ready,'\x03')]),
        ('config',[(ready,'C'),('Physical device','03\r'),(ready,'-'),
                   ('Remove which','D'),(ready,'A'),('Disable','N'),
                   ('HBIOS unit','2\r'),('Slice \[0-63','03\r'),(ready,'S'),('03: +-- +IDE0 +Fixed slice 3 +--',''),
                   ('Physical device','04\r'),(ready,'A'),('Disable','N'),
                   ('HBIOS unit','2\r'),('Slice \[0-63','04\r'),(ready,'+'),('Add which','E'),('HD512','A'),(ready,'S'),
                   ('04: +E +IDE0 +Fixed slice 4 +HD512',''),('Physical device','03\r'),
                   (ready,'A'),('Disable','V'),(ready,'S'),
                   ('03: +-- +HOST +Virtual floppy DSDD 80T +--',''),
                   ('Physical device','8\r'),(ready,'A'),('Disable','V'),
                   (ready,'+'),('Add which','I'),('Previous','.'),('Previous','.'),('MMF046','J'),
                   (ready,'S'),('08: +I +HOST +Virtual floppy DSDD 80T +Kaypro',''),
                   ('Physical device','\x03'),(ready,'\x03')]),
        ('config',[(ready,'C'),('Physical device','7\r'),(ready,'A'),('Disable','V'),
                   (ready,'1'),('Sides \\[S','S'),(ready,'2'),('Density \\[S','S'),
                   (ready,'3'),('Tracks per side','77\r'),(ready,'-'),
                   ('Remove which','H'),(ready,'S'),
                   ('Physical device','\r'),(ready,'\x03')]),
        ('config /bind h 7 mmf046','Incompatible'),
        ('config /set h usb0 mmf046','Incompatible'),
        ('config /bind h 7 ibm3740','Drive changed'),
        ('config /bind d 8 mmi008','Drive changed'),
        ('config /devices','08:  DI      HOST  Virtual floppy DSDD 80T'),
        ('config /bind f 4 mmf046','already assigned'),
        ('config /bind f 8 hd512','Incompatible'),
        ('mount i: usb0:/sigm/kay.dsk','mounted read/write'),
        ('pip i:test.com=a:ver.com[O]',''),
        ('pin','Open alias protected'),
        ('i:',''),
        ('a:mount d: /u','Leave all aliases'),
        ('a:',''),
        ('config /show','Media active on I'),
        ('config /bind d 3 ibm3740','Eject'),
        ('mount d: /u','offline'),
        ('mount d: usb0:/sigm/mm.dsk','mounted read/write'),
        ('config /show','Media active on D'),
        ('dir d:','NO FILE'),
        ('mount i: /u','offline'),
        ('config /bind d 3 ibm3740','Drive changed'),
        ('config /set d ide0 4','already assigned'),
        ('config /show','I: +MMF046'),
        ('config /set p usb0 mmi008','Drive changed'),
        ('mount p: usb0:/sigm/kay.dsk','Image size'),
        ('mount i: usb0:/sigm/kay.dsk','mounted read/write'),
        ('mount p: usb0:/sigm/mm.dsk','mounted read/write'),
        ('config /set p off','Eject'),
        ('dir i:','TEST +COM'),
        ('pip p:back.com=i:test.com[O]',''),
        ('p:back','BetterCP/M'),
        ('config /show','P: +MMI008'),
        ('big','62 KiB COM passed'),
        ('mount p: /u','offline'),
        ('config /set p ide0 15','Drive changed'),
        ('dir p:','NO FILE'),
        ('config /set a off','protected'),
        ('stat mem','Volume gateway'),
        ('c:',''),
        ('a:config /swap a b','Drive changed'),
        ('b:config /save','Restore A: to the boot slice'),
        ('b:config /set b off','protected'),
        ('b:config /bind a 3 mmi008','Drive changed'),
        ('b:mount a: usb0:/sigm/mm.dsk','mounted read/write'),
        ('b:dir a:','BACK +COM'),
        ('b:mount a: /u','offline'),
        ('b:config /swap a b','Drive changed'),
        ('a:',''),
        ('mount i: /u','offline'),
        *[(f'config /set {letter} usb0 ibm3740','Drive changed')
          for letter in 'bcdefghijklmnop'],
        ('config /show', r'(?s)' + '.*'.join(letter+': +IBM3740' for letter in 'BCDEFGHIJKLMNOP')),
        ('big','62 KiB COM passed'),
    ])


# Two emulator-only IDE headers precede slice 0. Keep only the drive
# records between disposable IDE sessions, under the existing USB lock.
MAP_OFFSET = (2 + 41) * 512
MAP_SIZE = 2 * 512
CACHE_OFFSET = (2 + 27) * 512
CACHE_SIZE = 8 * 512


def saved_maps(data):
    """Upgrade a legacy sidecar in memory, retaining the old recovery order."""
    if len(data) == MAP_SIZE + CACHE_SIZE:
        return data
    import binascii
    from check_banked_hbios_62k import catalogue
    table = bytes(catalogue())
    rows = {table[i:i+8]:table[i:i+128] for i in range(0,len(table),128)}
    out = bytearray(data + bytes(CACHE_SIZE))
    for i in (0,512):
        row = data[i:i+512]
        if row[:4] != b'BDM1' or binascii.crc_hqx(row[:510],65535) != int.from_bytes(row[510:],'little'):
            continue
        start = MAP_SIZE + i*4
        for j in range(16):
            entry = row[5+j*13:18+j*13]
            if entry[4] != 255:
                out[start+j*128:start+j*128+128] = rows.get(entry[5:],bytes(128))
        out[i+220] = 0xdb
        struct.pack_into('<H',out,i+221,binascii.crc_hqx(out[start:start+2048],65535))
        struct.pack_into('<H',out,i+510,binascii.crc_hqx(out[i:i+510],65535))
    return bytes(out)


def read_maps(disk):
    disk.seek(MAP_OFFSET)
    maps = disk.read(MAP_SIZE)
    disk.seek(CACHE_OFFSET)
    return maps + disk.read(CACHE_SIZE)


@contextmanager
def drive_session(work, lab, usb):
    ide = work/'session.ide'
    saved = usb.with_name(usb.name + '.drives')
    shutil.copyfile(lab/'Banked-USB.ide', ide)
    with ide.open('r+b') as disk:
        initial = read_maps(disk)
        check(len(initial) == MAP_SIZE + CACHE_SIZE, 'short IDE template')
        if saved.exists() or saved.is_symlink():
            check(saved.is_file() and not saved.is_symlink() and saved.stat().st_size in (MAP_SIZE, MAP_SIZE + CACHE_SIZE),
                  f'Invalid drive map. Move it aside to boot defaults: {saved}')
            initial = saved_maps(saved.read_bytes())
            disk.seek(MAP_OFFSET)
            disk.write(initial[:MAP_SIZE])
            disk.seek(CACHE_OFFSET)
            disk.write(initial[MAP_SIZE:])
    try:
        yield saved
    finally:
        with ide.open('rb') as disk:
            records = read_maps(disk)
        if records != initial:
            check(len(records) == MAP_SIZE + CACHE_SIZE, 'short IDE drive map')
            with TemporaryDirectory(dir=saved.parent) as tmp:
                stage = Path(tmp)/'drives'
                with stage.open('xb') as out:
                    out.write(records)
                    out.flush()
                    os.fsync(out.fileno())
                stage.replace(saved)


def persistence(work, lab):
    """Real cold boots, including a fresh session IDE and damaged saves."""
    import binascii
    usb = work/'copy.img'
    shutil.copyfile(lab/'Banked-USB.img', usb)
    original = digest(usb)
    with drive_session(work, lab, usb) as saved:
        boot(work, lab, usb, [
            ('config /set h usbhd z80hdb','Drive changed'),
            ('config /set e usb0 mmi008','Drive changed'),
            ('config /bind i 3 mmf046','Drive changed'),
            ('config /set p off','Drive changed'),
            ('config',[('Your choice','C'),('Physical device','10\r'),('Apply changes','A'),
                       ('Disable','V'),('Apply changes','1'),('Sides \\[S','S'),
                       ('Apply changes','2'),('Density \\[S','S'),('Apply changes','3'),
                       ('Tracks per side','77\r'),('Apply changes','-'),
                       ('Remove which','K'),('Apply changes','S'),
                       ('Physical device','\r'),('Your choice','\x03')]),
            ('config /bind k 10 ibm3740','Drive changed'),
            ('config /swap l m','Drive changed'),
            ('mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'),
            ('config /save','Drive assignments saved'),
            ('mount d: /u','offline'),
            ('config /set f usbhd z80hd','Drive changed'),
            ('config',[('Your choice','S'),('Save for cold boot','Y'),
                       ('Drive assignments saved',''),('Push ENTER','\r'),('Your choice','\x03')]),
            ('config /set g usbhd hd1k','Drive changed'),
            ('config /save g=2','CONFIG /SHOW'),
            ('big','62 KiB COM passed')])
    pair = saved.read_bytes()
    for i in (0,512):
        row = pair[i:i+512]
        check(row[:5] == b'BDM1'+bytes([1+i//512]) and
              binascii.crc_hqx(row[:510],65535) == int.from_bytes(row[510:],'little'),
              'invalid saved generation')
    check(b'SIGM' not in pair, 'mounted path persisted')
    with drive_session(work, lab, usb):
        boot(work,lab,usb,[
            ('config /show',r'(?s)D: +IBM3740 +250 KiB +HOST +Empty.*E: +MMI008.*F: +Z80HD.*G: +HD512.*H: +Z80HDB.*I: +MMF046.*P: +Unassigned'),
            ('config /devices',r'(?s)03: +DI +HOST +Virtual floppy DSDD 80T.*10: +K +HOST +Virtual floppy SSSD 77T.*11: +M +IDE0 +Fixed slice 11.*12: +L +IDE0 +Fixed slice 12'),
            ('config /bind k 10 mmf046','Incompatible'),
            ('mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'),
            ('dir d:','ZCPR2 +IDX'),
            ('mount d: /u','offline'),
            ('big','62 KiB COM passed')])
    # Torn newest copy, then a valid CRC with an unknown format.
    broken = bytearray(pair)
    broken[512+5+13*5+5] ^= 1
    for fix in (False, True):
        if fix:
            struct.pack_into('<H',broken,1022,binascii.crc_hqx(broken[512:1022],65535))
        saved.write_bytes(broken)
        with drive_session(work, lab, usb):
            boot(work,lab,usb,[('config /show',r'(?s)F: +HD512.*H: +Z80HDB')])
    broken[0] ^= 1
    saved.write_bytes(broken)
    with drive_session(work, lab, usb):
        boot(work,lab,usb,[('config /show',r'(?s)E: +IBM3740.*H: +HD512.*P: +HD512'),
                           ('big','62 KiB COM passed')])
    check(original == digest(usb), 'save changed USB media')
    print('PASS drive persistence, fallback and 62 KiB TPA')


def interactive(work,lab,library_file,folder,sd=None):
    import signal
    import fcntl
    if sd and (not sd.is_file() or sd.is_symlink() or sd.stat().st_size % 262144
               or not 0 < sd.stat().st_size <= 1073741824
               or (library_file.exists() and sd.samefile(library_file))):
        raise SystemExit('Use a separate SD file, multiple of 256 KiB, up to 1 GiB.')
    if not library_file.exists():
        source = work/'source'
        source.mkdir()
        for p in (folder or lab/'SIGM').iterdir():
            if p.is_file() and p.suffix.upper() in ('.DSK','.IMG','.RAW'):
                shutil.copyfile(p,source/p.name)
        if not any(p.name.upper()=='WORK.DSK' for p in source.iterdir()):
            (source/'WORK.DSK').write_bytes(bytes([229])*FULL)
        library(work,source,library_file)
    elif folder:
        raise SystemExit('Use a new --usb path to seed another collection. Existing USB left intact.')
    check(library_file.is_file() and not library_file.is_symlink()
          and 0 < library_file.stat().st_size < (1 << 40)
          and library_file.stat().st_size % 512 == 0, 'expected a whole-sector USB image below 1 TiB')
    with ExitStack() as stack:
        if sd:
            card = stack.enter_context(sd.open('rb'))
            try:
                fcntl.flock(card,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit(f'SD image already in use: {sd}') from None
            print('Persistent SD0', sd)
        handle = stack.enter_context(library_file.open('rb'))
        try:
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(
                f'USB image already in use: {library_file}\n'
                r'Close files, unmount images and press Ctrl-\ in the other emulator.' '\n'
                'Or use --usb with a new image path for a separate session.'
            ) from None
        with drive_session(work,lab,library_file) as saved:
            print('CONFIG /SAVE retains drive settings in',saved)
            print('Persistent USB0',library_file)
            print('Boot unit 2. Example commands for the supplied collection')
            print('MOUNT /HOSTS')
            print('MOUNT /DIR USB0:/SIGM/')
            print('MOUNT D: USB0:/SIGM/SIGMV104.DSK')
            print('MOUNT E: USB0:/SIGM/WORK.DSK')
            print(r'Close files and use MOUNT E: /U and MOUNT D: /U before Ctrl-\.')
            print('Other IDE changes are discarded on exit.',flush=True)
            signal.signal(signal.SIGQUIT,lambda *_: None)
            result = subprocess.run([lab/'rc2014-usb','-b','-a','-f','-r',lab/'RCZ80_std.rom',
                                     '-i','session.ide'] + (['-S', str(sd)] if sd else []),cwd=work,
                                    env=dict(os.environ,RC2014_USB0=str(library_file)))
            if result.returncode not in (0,-signal.SIGQUIT):
                result.check_returncode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--build',type=Path)
    mode.add_argument('--persistence',action='store_true',help='check CONFIG cold boots and recovery')
    mode.add_argument('--runtime',action='store_true',help='exercise CONFIG, device guards and A-P')
    mode.add_argument('--exchange',action='store_true',help='replace media through two aliases')
    mode.add_argument('--interactive',action='store_true')
    parser.add_argument('--folder',type=Path,help='seed a new lab USB with raw .DSK, .IMG and .RAW files')
    parser.add_argument('--sd',type=Path,help='attach a separate existing SD image')
    parser.add_argument('--usb',type=Path,help='persistent lab USB image')
    parser.add_argument('--log',type=Path,help='save regression transcript')
    parser.add_argument('--budget', type=Path, help='write build memory usage as JSON')
    args = parser.parse_args()
    lab = args.lab.resolve()
    with TemporaryDirectory() as t:
        work = Path(t)
        if args.build:
            build(work,args.build.resolve(),lab/'Banked-USB.ide',args.budget)
        elif args.interactive:
            interactive(work,lab,args.usb.absolute() if args.usb else lab/'Banked-USB.img',args.folder,
                        args.sd.absolute() if args.sd else None)
        else:
            if args.persistence:
                persistence(work,lab)
            elif args.runtime or args.exchange:
                runtime(work,lab,exchange=args.exchange)
            else:
                exercise(work,lab)
            if args.log:
                with args.log.open('xb') as f:
                    f.write((work/'console.log').read_bytes())
            print('Verified console transcript',len((work/'console.log').read_bytes()),'bytes')
