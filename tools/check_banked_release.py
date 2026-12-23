"""Check installed help, file copies and recovery from damaged CONFIG slots."""
import argparse
import os
from unittest.mock import patch
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from check_banked_linear import session
from check_banked_tpa import HIGH, LOW, SAVED, BIG, OVER, reserved, snapshot
from check_banked_usb import boot, check, SIZE, extract_ibm
from check_banked_large_usb import large_base
from romwbw_media import DISKDEFS


def queries(tpa, platform):
    return [('ver', 'BetterCP/M Banked 1[.]1'),
            ('ver /v', platform + r'[\s\S]*TPA available: ' + str(tpa) + 'K'),
            ('help mount', [('MOUNT -', ''), ('Choice', 'q')])]


def transfers(trace, base):
    yield 'mount d: usb0:/sigm/sigmv104.dsk', 'mounted read/write'
    yield 'config /set h hosthd z80hdb', 'Drive changed'
    yield 'mount h: usb0:/sigm/z80hdb.dsk', 'mounted read/write'
    for line in ['dir h:', 'pip h:=d:zcpr2.idx[ov]', 'pip h:=d:z2con.ws[ov]',
                 'pip h:=d:z2con.ws[o]', 'pip b:=h:z2con.ws[ov]', 'pip c:=b:z2con.ws[ov]']:
        offset = trace.stat().st_size
        start = time.monotonic()
        yield line, ''
        print('Elapsed including console %.2fs' % (time.monotonic()-start), flush=True)
        with trace.open('rb') as log:
            log.seek(offset)
            requests = log.read().splitlines()
        scans = requests.count(f'R {base+511}'.encode())
        print(len(requests),'USB operations,',scans,'directory tail reads')
        if line.startswith('pip h:=d:zcpr2'):
            check(0 < scans <= 10,'large allocation scan regression')
    yield 'dir c:', 'Z2CON +WS +120K'
    yield 'compare d:z2con.ws c:z2con.ws', 'FILES IDENTICAL'

def copies(w, lab, usb):
    from itertools import chain
    with usb.open('rb') as f:
        _, base = large_base(f)
    trace = w/'requests'
    with patch.dict(os.environ, RC2014_USB_TRACE=str(trace)):
        boot(w,lab,usb,chain(queries(63,'RomWBW HBIOS'),transfers(trace,base)),
             selector=HIGH,timeout=360)
    expected = extract_ibm((lab/'SIGM/SIGMV104.DSK').read_bytes(), b'Z2CON   WS ', 960)
    (w/'diskdefs').write_text(DISKDEFS)
    with (w/'session.ide').open('rb') as f:
        for n in (1,2):
            f.seek(1024+n*SIZE)
            (w/'slice.img').write_bytes(f.read(SIZE))
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',
                            'slice.img','0:z2con.ws',str(n)],cwd=w,check=True)
            check((w/str(n)).read_bytes()==expected,'copy mismatch on slice '+str(n))
    print('PASS D to H to B to C, independent 120 KiB comparisons')



def interrupt(w, lab, usb):
    """Stop the emulator during initialization, before publication of the file."""
    from check_banked_fat12 import blank, geometry, link
    from check_banked_fat16 import row

    original = blank(w,usb.name)
    start, span, root, data = geometry(original)
    for offset in (start,start+span):
        table = memoryview(original)[offset:offset+span]
        link(table,2,0xfff)
    original[root:root+32] = row(b'KEEP    TXT',2,512)
    original[data:data+512] = bytes(range(256))*2
    usb.write_bytes(original)

    class Interrupted(Exception):
        pass

    def stop(term):
        deadline = time.monotonic()+180
        with usb.open('rb',buffering=0) as stream:
            while time.monotonic()<deadline:
                stream.seek(data+512)
                if stream.read(512) == bytes([229])*512:
                    term.process.kill()
                    term.process.wait()
                    raise Interrupted
                time.sleep(.005)
        raise AssertionError('no write to free data area')

    try:
        boot(w,lab,usb,[('dup /create e: usb0:/test.dsk /full',stop)],selector=HIGH,timeout=120)
    except Interrupted:
        pass
    after = usb.read_bytes()
    check(after[:data+512] == original[:data+512],'metadata or sentinel changed')
    check(after[data+512:data+1024] != original[data+512:data+1024],'no data written')
    check(after[data+500*512:] == original[data+500*512:],'missed interruption window')
    subprocess.run(['/sbin/fsck_msdos','-n',usb],check=True)
    boot(w,lab,usb,[('dup /create e: usb0:/test.dsk','Image created'),
                    ('mount e: usb0:/test.dsk','mounted read/write'),
                    ('dir e:','NO FILE')],selector=LOW,timeout=150)
    check(usb.read_bytes()[data:data+512]==original[data:data+512],'lost existing file')
    subprocess.run(['/sbin/fsck_msdos','-n',usb],check=True)
    print('PASS interrupted initialization, original file, retry and FAT checks')


def damage(disk, sector):
    with disk.open('r+b') as f:
        pos = 1024 + sector*512 + 16
        f.seek(pos)
        altered = f.read(1)[0] ^ 1
        f.seek(pos)
        f.write(bytes([altered]))


def recovery(w, lab, usb):
    disk = w/'session.ide'
    before = reserved(disk)
    boot(w,lab,usb,[('config /set m ram','Drive changed'),SAVED],selector=HIGH,timeout=100)
    first = snapshot(before,disk,27,41)
    boot(w,lab,usb,[('config /swap m n','Drive'),SAVED],selector=LOW,timeout=100)
    both = snapshot(first,disk,31,42)
    for sector in (42,31):
        damage(disk,sector)
        boot(w,lab,usb,[('config /show','M: +RAM256')],selector=HIGH,timeout=100)
        damage(disk,sector)
        check(reserved(disk)==both,'boot rewrote corrupt records')
        print('PASS fallback after damage to sector',sector,flush=True)
    for sector in (41,42):
        damage(disk,sector)
    boot(w,lab,usb,[('config /show','M: +HD512'),('config /set m ram','Drive changed'),SAVED],
         selector=LOW,timeout=100)
    boot(w,lab,usb,[('config /show','M: +RAM256'),BIG],selector=HIGH,timeout=100)
    print('PASS defaults and re-save after loss of both CONFIG records')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    parser.add_argument('mode',choices=['linear','copy','recovery','interrupt'])
    parser.add_argument('--log',type=Path)
    args = parser.parse_args()
    lab = args.lab.resolve()
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        try:
            if args.mode == 'linear':
                (w/'disks/images').mkdir(parents=True)
                shutil.copyfile(lab/'disks/drivea.dsk',w/'disks/drivea.dsk')
                session(lab/'cpmsim',w,queries(63,'cpmsim')+[BIG,OVER])
            else:
                usb = w/'usb.img'
                shutil.copyfile(lab/'Banked-USB.ide',w/'session.ide')
                if args.mode != 'interrupt':
                    shutil.copyfile(lab/'Banked-USB.img',usb)
                if args.mode == 'copy':
                    copies(w,lab,usb)
                elif args.mode == 'interrupt':
                    interrupt(w,lab,usb)
                else:
                    recovery(w,lab,usb)
        finally:
            if args.log and (w/'console.log').exists():
                shutil.copyfile(w/'console.log',args.log)
