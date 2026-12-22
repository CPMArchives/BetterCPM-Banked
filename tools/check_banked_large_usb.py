"""Create or qualify a separate mixed-size USB0 lab volume without editing the seed."""
import argparse
import os
import shutil
import struct
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from romwbw_media import SIZE
from check_banked_usb import FULL, extract_ibm, add_pin_probe, boot, digest, library, START, DATA
from check_banked_hbios_62k import ROOT, select_fdf, check

DRIVES = dict(e='MMI008', f='Z80HD', g='HD1K', h='Z80HDB', i='HD512')


def sample(folder, name):
    fmt = select_fdf(ROOT/'metadata/DISK.FDF', name)
    mapping = fmt.raw_record_map() if name == 'MMI008' else None
    with (folder/(name+'.DSK')).open('xb') as disk:
        disk.truncate(fmt.image_bytes)
        def put(record, data):
            pos = fmt.reserved_records + record
            if mapping:
                pos += mapping[pos % fmt.spt] - pos % fmt.spt
            disk.seek(pos * 128)
            disk.write(data)

        directory = bytearray([229])*((fmt.drm+1)*32)
        def entry(slot, filename, block, count):
            row = bytearray(32)
            row[1:12] = filename
            row[15] = count
            struct.pack_into('<H', row, 16, block)
            directory[slot*32:slot*32+32] = row

        entry(0, b'README  TXT', fmt.directory_blocks, 1)
        put(fmt.directory_blocks*fmt.block_bytes//128,
            (name+' USB test disk\r\n').encode().ljust(128,b'\x1a'))
        if name == 'Z80HDB':
            entry(fmt.drm,b'LAST    BIN',fmt.dsm,128)
            for i in range(128):
                put(fmt.dsm*128+i,bytes([i])*128)
        for i in range(0,len(directory),128):
            put(i//128,directory[i:i+128])


def seed(w, lab, dest):
    src = w/'images'
    src.mkdir()
    for n in (104,105):
        shutil.copy(lab/'SIGM'/f'SIGMV{n}.DSK',src)
    for name in DRIVES.values():
        sample(src,name)
    (src/'WORK.DSK').write_bytes(b'\xe5'*FULL)
    library(w,src,dest)


def large_base(disk):
    """Z80HDB.DSK in the lab's /SIGM directory, in 512-byte sectors."""
    def sector(n):
        return START + DATA + (n-2)*16
    disk.seek((sector(7)+1)*512)
    entries = disk.read(7680)
    offset = next(i for i in range(0,len(entries),32) if entries[i:i+11]==b'Z80HDB  DSK')
    start = (struct.unpack_from('<H',entries,offset+20)[0]<<16) + struct.unpack_from('<H',entries,offset+26)[0]
    return start, sector(start)


def performance(w, lab, source):
    """Measure command-level I/O on a copy, including a live cache reset probe."""
    usb = w/'mixed.img'
    shutil.copyfile(source, usb)
    shutil.copyfile(lab/'Banked-USB.ide', w/'session.ide')
    add_pin_probe(w, 'large-login.mac')
    with usb.open('rb') as disk:
        _, base = large_base(disk)
        original = (lab/'SIGM/SIGMV104.DSK').read_bytes()
        expected = extract_ibm(original, b'ZCPR2   IDX')
    trace = w/'requests'
    counts = {}

    def timed():
        for line, marker in [
            ('mount d: usb0:/sigm/sigmv104.dsk', 'mounted read/write'),
            ('config /set h usbhd z80hdb', 'Drive changed'),
            ('mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'),
            ('dir h:', 'LAST'),
            ('pip h:=d:zcpr2.idx[ov]', ''),
            ('dir h:', '523984K FREE'),
            ('pin', 'Large vector rebuilt'),
            ('dir h:', '524000K FREE'),
            ('big', '62 KiB COM passed')]:
            check(trace.exists(), 'rebuild rc2014-usb with USB trace support')
            offset = trace.stat().st_size
            start = time.monotonic()
            yield line, marker
            elapsed = time.monotonic() - start
            with trace.open('rb') as log:
                log.seek(offset)
                requests = log.read().splitlines()
            tails = requests.count(f'R {base+511}'.encode())
            print(f'{elapsed:.2f}s, {len(requests)} USB requests, {tails} directory tail reads')
            if line.startswith('pip '):
                counts['copy'] = tails
                check(any(r.startswith(b'W ') for r in requests), 'PIP did not write')
                with usb.open('rb') as disk:
                    disk.seek(base*512)
                    directory = disk.read(256*1024)
                    rows = [directory[i:i+32] for i in range(0,len(directory),32)
                            if directory[i:i+12] == b'\x00ZCPR2   IDX']
                    check(len(rows)==1 and rows[0][15]==96, 'destination extent')
                    block = struct.unpack_from('<H', rows[0], 16)[0]
                    check(16 < block < 32767, 'destination block')
                    disk.seek(base*512 + block*16384)
                    check(disk.read(12288)==expected, 'copied data mismatch')
            if line == 'pin':
                counts['reset'] = tails

    with patch.dict(os.environ, RC2014_USB_TRACE=str(trace)):
        boot(w, lab, usb, timed(), timeout=300)
    check(0 < counts['copy'] <= 10, 'repeated large allocation scans during copy')
    # Initial login, function 37, function 13, erase search and rebuild.
    check(counts['reset']==5, f'unexpected reset scans {counts}')
    print('PASS verified 12 KiB copy, resets, erase and 62 KiB TPA')


def copies(w, lab, source):
    """Replay the 120 KiB SIG/M transfer across USB and native HD512 drives."""
    check_seed(source)
    usb = w/'mixed.img'
    ide = w/'session.ide'
    shutil.copyfile(source, usb)
    shutil.copyfile(lab/'Banked-USB.ide', ide)
    expected = extract_ibm((lab/'SIGM/SIGMV104.DSK').read_bytes(), b'Z2CON   WS ', 960)
    add_pin_probe(w, 'short-login.mac')

    def commands():
        yield 'pin', 'Short vectors passed'
        yield 'mount d: usb0:/sigm/sigmv104.dsk', 'mounted read/write'
        yield 'config /set h usbhd z80hdb', 'Drive changed'
        yield 'mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'
        for line in ('pip h:=d:z2con.ws[ov]', 'pip h:=d:z2con.ws[o]',
                     'pip b:=h:z2con.ws[ov]', 'pip c:=b:z2con.ws[ov]'):
            start = time.monotonic()
            yield line, ''
            print(f'{time.monotonic()-start:.2f}s', flush=True)
        yield 'dir c:', '8056K FREE'
        yield 'big', '62 KiB COM passed'

    boot(w, lab, usb, commands(), timeout=180)
    with ide.open('rb') as disk:
        for slot in (1, 2):
            disk.seek(1024 + slot*SIZE)
            (w/'slice.img').write_bytes(disk.read(SIZE))
            out = f'copy{slot}.ws'
            subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw',
                            'slice.img', '0:z2con.ws', out], cwd=w, check=True)
            check((w/out).read_bytes()==expected, f'slice {slot} copy mismatch')
    print('PASS both native copies match all 122880 original bytes')


def browse(w, lab, source):
    """List mixed images and a multi-cluster fixture on a disposable copy."""
    usb = w/'browse.img'
    shutil.copyfile(source, usb)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
    before = digest(usb)
    baseline = boot(w,lab,usb,[
        ('mount /dir',r'SIGM/ +<DIR>'),
        ('mount d: usb0:/sigm/sigmv104.dsk','mounted read/write'),
        ('mount /dir usb0:/sigm/',r'Z80HDB\.DSK +536870912'),
        ('mount /dir usb0:/sigm',r'SIGMV104\.DSK +256256'),
        ('mount /dir usb0:/missing/','Folder not found'),
        ('mount /dir usb0:/sigm//','MOUNT /DIR'),
        ('config /show',r'D: +IBM3740 +250 KiB +USB0 +/SIGM/SIGMV104.DSK'),
        ('dir d:','ZCPR2 +IDX'),
        ('mount d: /u','offline'),
        ('big','62 KiB COM passed')])
    check(before == digest(usb) and baseline == digest(w/'session.ide'), 'browse changed media')
    import re
    text = (w/'console.log').read_bytes().decode('latin1')
    for name in DRIVES.values():
        size = select_fdf(ROOT/'metadata/DISK.FDF', name).image_bytes
        check(re.search(rf'{name}\.DSK +{size}\r',text),f'wrong listing for {name}')

    def entry(name, attr, cluster=0, size=0):
        row = bytearray(32)
        struct.pack_into('<11sB',row,0,name,attr)
        struct.pack_into('<H',row,20,cluster>>16)
        struct.pack_into('<HI',row,26,cluster&65535,size)
        return row

    def offset(n):
        return (START+DATA+(n-2)*16)*512

    with usb.open('r+b') as disk:
        disk.seek((START+32)*512)
        fat = disk.read(600*512)
        first,last,empty = [i for i in range(8,76000,2)
                            if fat[4*i:4*i+4] == bytes(4)][:3]
        for base in (32,632):
            for n,link in [(first,last),(last,0xfffffff),(empty,0xfffffff)]:
                disk.seek((START+base)*512+4*n)
                disk.write(struct.pack('<I',link))
        disk.seek(offset(2))
        disk.write(entry(b'PAGES      ',16,first)+bytes(32))
        disk.seek(offset(first))
        disk.write(entry(b'EMPTY      ',16,empty))
        for name,attr in [(b'SKIP    TXT',32),(b'LABEL   DSK',8),
                          (b'LONG    DSK',15),(b'\xe5ONE    DSK',32)]:
            disk.write(entry(name,attr))
        for i in range(18):
            disk.write(entry(f'DISK{i:04d}DSK'.encode(),32))
        disk.write(b'\xe5'*(8192-23*32))
        disk.seek(offset(last))
        disk.write(entry(b'LAST    DSK',33,size=0xffffffff)+b'\xe5'*(8192-32))
        disk.seek(offset(empty))
        disk.write(bytes(8192))
    before = digest(usb)
    boot(w,lab,usb,[
        ('mount /dir usb0:/pages/empty/','No disk images or folders'),
        ('mount /dir usb0:/pages/',[('More','Q')]),
        ('mount /dir usb0:/pages/',[('More','\r'),(r'LAST\.DSK +4294967295 +R/O','')]),
        ('big','62 KiB COM passed')])
    text = (w/'console.log').read_bytes()
    check(text.count(b'LAST.DSK') == 1 and not any(x in text for x in
          [b'SKIP.TXT',b'LABEL.DSK',b'LONG.DSK',b'ONE.DSK',b'Cannot read FAT32']),
          'paging, filtering or end-of-chain error')
    check(before == digest(usb), 'browse wrote to fixture')
    print('PASS root, mixed sizes, live mount, nested folders, paging, FAT chain and 62 KiB')


def check_seed(source):
    # A user may have already copied files to the interactive lab disk.
    # Reject a changed directory before waiting for the fixed free-space marker.
    with source.open('rb') as disk:
        _, base = large_base(disk)
        disk.seek(base*512)
        directory = disk.read(256*1024)
    live = [directory[i+1:i+12] for i in range(0,len(directory),32)
            if directory[i] < 32]
    check(live == [b'README  TXT', b'LAST    BIN'],
          'Z80HDB directory changed. Use --seed with a new filename for --test.')


def qualify(w, lab, source):
    check_seed(source)
    usb = w/'mixed.img'
    shutil.copyfile(source,usb)
    shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
    add_pin_probe(w,'large-tail.mac')
    setup = [('mount d: usb0:/sigm/sigmv104.dsk','mounted read/write')]
    for drive,name in DRIVES.items():
        kind = 'usb0' if drive == 'e' else 'usbhd'
        setup += [(f'config /set {drive} {kind} {name}','Drive changed'),
                  (f'mount {drive}: usb0:/sigm/{name}.dsk','mounted read/write'),
                  (f'type {drive}:readme.txt',name+' USB test disk')]
    end = [('dir d:','CATALOG +104'),('big','62 KiB COM passed')]
    end += [(f'mount {d}: /u','offline') for d in 'defghi']
    writes = [(f'pip {d}:probe.com=a:ver.com[OV]','') for d in DRIVES]
    writes += [('pin','Last record updated'), ('dir h:','523984K FREE')]
    ready = r'Your choice: \[ \]\x08\x08'
    menu = [('config', [
        (ready,'C'), ('Physical device','05\r'), ('Unassign','H'),
        ('Clear bindings','Y'), ('Push ENTER','\r'), ('05: +-- +USB0 +Virtual hard disk',''),
        ('Physical device','\r'), (ready,'D'), ('Select drive','F'), ('Apply changes','A'),
        ('Device number','05\r'), ('Apply changes','B'), ('Z80HDB','C'),
        ('Apply changes','S'), ('Push ENTER','\r'), (r'\[F\]  05  USB0  Z80HD ',''),
        (ready,'\x03'), (ready,'\x03')])]
    first = [step for step in setup if not step[0].startswith('config /set f ')]
    boot(w,lab,usb,menu+first+writes+end,timeout=300)
    # Inspect the host file independently of the guest transfer machinery.
    with usb.open('rb') as disk:
        start, base = large_base(disk)
        disk.seek(base*512+(512<<20)-16384)
        expected = b''.join(bytes([n])*128 for n in range(127)) + b'Z'*128
        check(disk.read(16384)==expected, 'wrong last block or record wrap')
    boot(w,lab,usb,setup+[(d+':probe','BetterCP/M') for d in DRIVES]+end,timeout=300)
    print("Mixed USB disks, final block, persisted programs and 62 KiB passed")
    # Break a late FAT link on the disposable copy, beyond cluster 65535.
    # All refusals must leave the USB byte-for-byte unchanged.
    with usb.open('r+b') as disk:
        for base in (32,632):
            disk.seek((START+base)*512+4*(start+65400))
            disk.write(struct.pack('<I',start+65399))
    before = digest(usb)
    boot(w,lab,usb,[
        ('config /set f usb0 z80hd','Incompatible'),
        ('config /set f usbhd mmi008','Incompatible'),
        ('config /bind f 5 z80hdb','Incompatible'),
        ('config /set h usbhd z80hdb','Drive changed'),
        ('mount h: usb0:/sigm/hd1k.dsk','Image size'),
        ('mount h: usb0:/sigm/z80hdb.dsk','requires contiguous'),
        ('big','62 KiB COM passed')],timeout=60)
    check(digest(usb)==before,'Unexpected USB write')
    print('Device, size and chain rejections left USB unchanged')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--browse',type=Path,help='qualify MOUNT /DIR on a mixed image copy')
    group.add_argument('--seed',type=Path)
    group.add_argument('--test',type=Path)
    group.add_argument('--performance',type=Path,help='profile PIP and check allocation vector reuse')
    group.add_argument('--copies',type=Path,help='time SIG/M to H: to B: to C: and compare both slices')
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        w = Path(temp)
        if args.browse:
            browse(w,args.lab.resolve(),args.browse)
        elif args.copies:
            copies(w, args.lab.resolve(), args.copies)
        elif args.performance:
            performance(w, args.lab.resolve(), args.performance)
        else:
            (seed if args.seed else qualify)(w,args.lab.resolve(),args.seed or args.test)
