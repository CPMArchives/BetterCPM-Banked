"""Disposable RC2014 FAT32 experiment. Requires macOS newfs_msdos and z80asm."""
import argparse
import os
import re
import signal
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

from check_banked_hbios_62k import ROOT, SRC, PROMPT, Terminal, assemble, check, digest
from fixtures.hbios103.sigm_media import LIBRARY, BOOT_IO, HEADER
from romwbw_media import SIZE, DISKDEFS

SECTORS = 1228800
START = (LIBRARY-HEADER)//512
DATA = 32+600*2
FULL = 77*26*128


def volume(work, source, *, start=START, sizes=()):
    fat = work/'library.fat'
    with fat.open('wb') as f:
        f.truncate(SECTORS*512)
    subprocess.run(['/sbin/newfs_msdos','-F','32','-c','16','-S','512','-s',str(SECTORS),
                    '-h','4','-u','16','-o',str(start),str(fat)], check=True)
    # Interleave the two files, crossing 16-bit cluster and FAT sector boundaries.
    used = {2}
    with fat.open('r+b') as f:
        def write(offset, data):
            f.seek(offset)
            f.write(data)

        def cluster(n):
            return 512*DATA+(n-2)*8192

        def chain(numbers):
            for n, following in zip(numbers, numbers[1:]+[0xfffffff]):
                check(n not in used, 'overlapping clusters')
                used.add(n)
                for base in (32,632):
                    write(512*base+4*n,struct.pack('<I',following))

        def entry(name, n, size=0):
            row = bytearray(32)
            row[:11] = name.ljust(11).encode()
            row[11] = 32 if size else 16
            struct.pack_into('<H',row,20,n>>16)
            struct.pack_into('<HI',row,26,n&65535,size)
            return row

        chain([7])
        write(cluster(2),entry('SIGM',7))
        write(cluster(7),entry('.',7)+entry('..',0)+bytes([229])*448)
        paths = sorted(p for p in source.iterdir() if p.suffix.upper() in ('.DSK','.IMG','.RAW') and p.is_file())
        check(0 < len(paths) <= 240, 'demo needs 1..240 disk images')
        linear = any(p.stat().st_size > 1048576 for p in paths)
        cursor = 0
        names = set()
        for i, path in enumerate(paths):
            name = path.stem.upper()
            check(re.fullmatch(r'[A-Z0-9_-]{1,8}',name) and path.name.upper() not in names,
                  f'invalid or duplicate short name {path.name}')
            names.add(path.name.upper())
            size = path.stat().st_size
            data = None if size > 1048576 else path.read_bytes()
            if size not in sizes:
                check(data is not None, f'{path.name}: unknown large image size')
                check(2*26*128+2048 <= len(data) <= FULL and
                      (not sizes or name.startswith('SIGMV')),
                      f'{path.name}: supply a full raw image matching a supported FDF')
                data = data.ljust(FULL,b'\xe5')
            # Alternate low and high cluster numbers to force fragmentation.
            size = len(data) if data is not None else size
            count = (size+8191)//8192
            numbers = list(range(120+cursor,120+cursor+count)) if linear else [120+k//2+(65536 if k%2 else 0) for k in range(cursor,cursor+count)]
            cursor += count
            check(max(numbers)<(SECTORS-DATA)//16+2,'library exceeds test volume')
            chain(numbers)
            write(cluster(7)+512+32*i,entry(name.ljust(8)+path.suffix[1:].upper(),numbers[0],size))
            if data is None:
                with path.open('rb') as src:
                    f.seek(cluster(numbers[0]))
                    shutil.copyfileobj(src,f,1<<20)
                continue
            for k,n in enumerate(numbers):
                write(cluster(n),data[k*8192:(k+1)*8192])
        print('FAT32 /SIGM/', ' '.join(sorted(names)), flush=True)
        for info in (1,7):
            write(info*512+488,struct.pack('<II',(SECTORS-DATA)//16-len(used),3))
    subprocess.run(['/sbin/fsck_msdos','-n',str(fat)], check=True)
    return fat, used


def prepare(work, lab, source):
    base = lab/'Banked-RC2014.ide'
    check(digest(base)=='32a4f3d4ae4ba9a66e2689741bd2c0b0da0a03b801150ed5468564a68f61b8e5',
          'requires the capability-validation RC2014 lab image')
    raw = bytearray(base.read_bytes())
    io = (ROOT/'src/banked/romwbw/io.mac').read_text()
    def asm(name, text, origin):
        return assemble(work,shutil.which('z80asm'),name,text,origin)
    original, old = asm('original',io,0x7800)
    mapping, control = (SRC/'fat-io.inc').read_text().split('; -- control --')
    io = io[:io.index('        ; Library starts')]+mapping+io[io.index('NATIVE:'):]
    io = io[:io.index('; Private engineering')]+control+io[io.index('MMBIND:'):]
    code, labels = asm('fat-io',io,0x7800)
    check(len(code)<=896, 'I/O overlaps FAT map')
    oldbind = BOOT_IO + old['MMBIND']-0x7800
    check(original[:oldbind-BOOT_IO][:30]==raw[BOOT_IO:BOOT_IO+30], 'I/O header mismatch')
    code = code[:labels['MMBIND']-0x7800]+raw[oldbind:oldbind+128]
    raw[BOOT_IO:BOOT_IO+1024] = code.ljust(1024,b'\0')
    raw[BOOT_IO+30] = 16
    raw[BOOT_IO+35] = 2
    mount = asm('fat-mount','USB EQU 0\n'+(SRC/'fat-mount.mac').read_text(),256)[0]
    # Replace MOUNT in the disposable A: copy, leaving other utilities intact.
    (work/'diskdefs').write_text(DISKDEFS)
    (work/'mount.com').write_bytes(mount)
    a = work/'a.img'
    a.write_bytes(raw[HEADER:HEADER+SIZE])
    for cmd,args in [('cpmrm',['0:mount.com']),('cpmcp',['mount.com','0:mount.com'])]:
        subprocess.run([cmd,'-T','raw','-f','bettercpm-romwbw',a,*args],cwd=work,check=True)
    raw[HEADER:HEADER+SIZE] = a.read_bytes()
    for word in (1,54):
        struct.pack_into('<H',raw,512+2*word,(START+SECTORS)//64)
    for word in (57,60):
        struct.pack_into('<I',raw,512+2*word,START+SECTORS)
    fat, used = volume(work,source)
    disk = work/'session.ide'
    with disk.open('wb') as f, fat.open('rb') as src:
        f.write(raw)
        f.truncate(LIBRARY+SECTORS*512)
        f.write(src.read(DATA*512))
        for n in sorted(used):
            pos = DATA*512+(n-2)*8192
            src.seek(pos)
            f.seek(LIBRARY+pos)
            f.write(src.read(8192))
    return disk


def exercise(work, lab, disk):
    rc = lab/'rc2014'
    command = [str(rc),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',disk.name]
    term = Terminal(rc,work,command=command)
    def send(command, marker):
        print(command,flush=True)
        term.type_command(command)
        term.expect(marker,15)
        term.expect(PROMPT,15)
    try:
        term.expect(r'Boot \[H=Help\]:')
        time.sleep(.4)
        os.write(term.master,b"2")
        time.sleep(.15)
        os.write(term.master,bytes([13]))
        term.expect(PROMPT)
        send('mount d: /sigm/sigmv104.dsk','mounted read only')
        send('dir d:', 'CATALOG +104')
        send('big','62 KiB COM passed')
        send('type d:-catalog.104','Volume 104')
        send('pip p:check.idx=d:zcpr2.idx[O]', '')
        send('mount d: /sigm/missing.dsk','Assignment unchanged')
        send('dir d:', 'CATALOG +104')
        send('mount d: /sigm/sigmv105.dsk','mounted read only')
        send('type d:-catalog.105','Volume 105')
        send('dup /format d:', 'DUP needs a writable floppy image')
        send('mount d: /u','D: offline')
        send('config /show','D: +unassigned')
    finally:
        term.close()
        (work/'terminal.log').write_bytes(term.data)
    with disk.open('rb') as f, (work/'library.fat').open('rb') as src:
        f.seek(LIBRARY)
        for _ in range(SECTORS//2048):
            check(f.read(1048576)==src.read(1048576),'FAT volume changed')
    # SIG/M 104 ZCPR2.IDX uses blocks 229..240. Independently unskew
    # its 96 records and compare with the P: file copied by guest PIP.
    data = (lab/'SIGM/SIGMV104.DSK').read_bytes()
    expected = bytearray()
    for record in range(229*8,241*8):
        track, sector = divmod(record,26)
        pos = ((track+2)*26+(sector*6)%26+sector//13)*128
        expected.extend(data[pos:pos+128])
    with disk.open('rb') as f:
        f.seek(HEADER+15*SIZE)
        (work/'p.img').write_bytes(f.read(SIZE))
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','p.img',
                    '0:check.idx','check.idx'],cwd=work,check=True)
    check((work/'check.idx').read_bytes()==expected, 'fragmented PIP mismatch')
    print('PASS PIP 12288 bytes and FAT volume unchanged')
    print('PASS RC2014 FAT32 and 62 KiB TPA')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    parser.add_argument('--interactive',action='store_true')
    parser.add_argument('--folder',type=Path,help='interactive IBM 3740 .DSK directory')
    args = parser.parse_args()
    if args.folder and not args.interactive:
        parser.error('--folder requires --interactive')
    lab = args.lab.resolve()
    with TemporaryDirectory() as folder:
        work = Path(folder)
        disk = prepare(work,lab,args.folder or lab/'SIGM')
        if args.interactive:
            print(r'Boot 2 then MOUNT D: /SIGM/NAME.DSK or MOUNT D: /U. Ctrl-\ exits.',flush=True)
            signal.signal(signal.SIGQUIT, lambda *_: None)
            result = subprocess.run([lab/'rc2014','-b','-a','-f','-r',lab/'RCZ80_std.rom',
                                     '-i',disk.name],cwd=work)
            if result.returncode not in (0,-signal.SIGQUIT):
                result.check_returncode()
        else:
            exercise(work,lab,disk)
