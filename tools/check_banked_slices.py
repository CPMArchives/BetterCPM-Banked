"""Exercise both standalone slice layouts against disposable combo-shaped disks."""
from pathlib import Path
import argparse
import hashlib
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
from check_banked_tpa import BIG, HIGH, LOW, SAVED
from check_banked_usb import boot, check, ide_header, SIZE


def outside(path, start, end):
    result = hashlib.sha256()
    with path.open('rb') as disk:
        for a,b in [(0,start),(end,path.stat().st_size)]:
            disk.seek(a)
            while a<b:
                part=disk.read(min(1<<20,b-a))
                check(part, 'truncated disk')
                result.update(part)
                a+=len(part)
    return result.digest()


def exercise(w, lab, kind, index, definitions, installed=None, *, timeout=100):
    if installed is None:
        data=(lab/(kind+'_banked.img')).read_bytes()
    else:
        with installed.open('rb') as src:
            src.seek((1048576 if kind=='hd1k' else 0)+index*(8388608 if kind=='hd1k' else SIZE))
            data=src.read()
    modern=kind=='hd1k'
    prefix=1048576 if modern else 0
    size=8388608 if modern else SIZE
    check(len(data)==size,'slice size')
    ide=w/'session.ide'
    usb=w/'usb.img'
    usb.write_bytes(bytes(1<<20))
    mbr=bytearray(512)
    if modern:
        struct.pack_into('<B3xII',mbr,450,46,2048,1048576)
    fat=prefix+size*64
    struct.pack_into('<B3xII',mbr,466,6,fat//512,786432)
    mbr[510:]=b'\x55\xaa'
    start=1024+prefix+size*index
    end=start+size
    with ide.open('xb') as f:
        f.write(ide_header(bytes(SIZE),116))
        if installed is not None:
            with installed.open('rb') as src:
                shutil.copyfileobj(src,f)
        else:
            f.write(mbr)
            f.seek(start-512)
            f.write(b'P'*512)
            f.write(data)
            f.write(b'N'*512)
            f.seek(1024+fat+512)
            f.write(b'F'*512)
        f.truncate(1024+116*SIZE)
    guard=outside(ide,start,end)
    target=f'2.{index}'
    boot(w,lab,usb,[('config /show',rf'A: +{kind.upper()} +8 MiB'),BIG,
          ('pip a:copy.com=a:ver.com[ov]',''),('dir a:copy.com','COPY +COM'),
          ('assign b:=','B:='), ('config /set m ram','Drive changed'),SAVED],boot_unit=target,selector=HIGH,timeout=timeout)
    boot(w,lab,usb,[('config /show','M: +RAM256'),('max62','62 KiB COM passed'),
          ('dir a:copy.com','COPY +COM')],boot_unit=target,selector=LOW,timeout=timeout)
    check((w/'console.log').read_bytes().count(f'Booting Disk Unit 2, Slice {index},'.encode())==2,'boot selection')
    check(guard==outside(ide,start,end),'changed bytes outside Banked slice')
    with ide.open('rb') as f:
        f.seek(start)
        after=f.read(size)
    base=256*512 if modern else 0
    changes=[i for i in range(256) if after[base+i*512:base+(i+1)*512]!=data[base+i*512:base+(i+1)*512]]
    check(changes==[27,28,29,30,41], f'unexpected kernel changes {changes}')
    if modern:
        check(after[:16512]==data[:16512],'boot area or reserved extents changed')
    shutil.copyfile(definitions,w/'diskdefs')
    (w/'after.img').write_bytes(after)
    fmt='wbw_'+kind
    subprocess.run(['fsck.cpm','-n','-f',fmt,'after.img'],cwd=w,check=True)
    for file in ('ver','copy'):
        subprocess.run(['cpmcp','-f',fmt,'after.img','0:'+file+'.com',file],cwd=w,check=True)
    check((w/'ver').read_bytes()==(w/'copy').read_bytes(),'PIP data mismatch')
    print('PASS',kind,target,'63/62 KiB, CONFIG replay, PIP, surrounding bytes',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('lab',type=Path)
    p.add_argument('diskdefs',type=Path,help='RomWBW Source/Images/diskdefs')
    p.add_argument('--kind',choices=['hd512','hd1k'],nargs='+',default=['hd512','hd1k'])
    p.add_argument('--slice',type=int,default=6,choices=range(6,64))
    args=p.parse_args()
    for kind in args.kind:
        with TemporaryDirectory() as d:
            exercise(Path(d),args.lab.resolve(),kind,args.slice,args.diskdefs.resolve())
