"""Create or qualify a separate mixed-size USB0 lab volume without editing the seed."""
import argparse
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory

from check_banked_usb import FULL, add_pin_probe, boot, digest, library, START, DATA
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


def qualify(w, lab, source):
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
        ('Device number','05\r'), ('Apply changes','B'), ('Z80HDB','B'),
        ('Apply changes','S'), ('Push ENTER','\r'), (r'\[F\]  05  USB0  Z80HD ',''),
        (ready,'\x03'), (ready,'\x03')])]
    first = [step for step in setup if not step[0].startswith('config /set f ')]
    boot(w,lab,usb,menu+first+writes+end,timeout=300)
    # Inspect the host file independently of the guest transfer machinery.
    with usb.open('rb') as disk:
        def cluster(n):
            return (START+DATA+(n-2)*16)*512
        disk.seek(cluster(7)+512)
        entries = disk.read(7680)
        offset = next(i for i in range(0,len(entries),32) if entries[i:i+11]==b'Z80HDB  DSK')
        start = (struct.unpack_from('<H',entries,offset+20)[0]<<16) + struct.unpack_from('<H',entries,offset+26)[0]
        disk.seek(cluster(start)+(512<<20)-16384)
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
    group.add_argument('--seed',type=Path)
    group.add_argument('--test',type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        w = Path(temp)
        (seed if args.seed else qualify)(w,args.lab.resolve(),args.seed or args.test)
