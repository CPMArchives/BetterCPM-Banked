"""Qualify the optional cpmsim linear profile on isolated image copies."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
from time import monotonic

from build_banked_linear import ROOT, build
from check_banked_calls import assemble, check
from test_romwbw_system import Terminal

LARGE = ('TORONTO','DOSGG','OAK','WALNUT')
SMALL = ('GUIDES','GAMES','INFOCOM','BOSKUG','MODERNIF')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1048576),b''):
            h.update(data)
    return h.hexdigest()


def reference(path, small):
    """Decode raw z80pack directory and physical extents independently of the guest."""
    block, slots, exm = (2048,1024,0) if small else (16384,8192,7)
    extents = defaultdict(list)
    entries = []
    expected = {}
    used = set(range(slots*32//block))
    with path.open('rb') as f:
        for i in range(slots):
            entry = f.read(32)
            if entry[0]==229:
                continue
            entries.append(entry)
            number = (entry[14]&63)*32+(entry[12]&31)
            count = (number & exm)*128+entry[15]
            ids = struct.unpack_from('<8H',entry,16)
            extents[entry[:12]].append((number//(exm+1),count,ids))
        for name,parts in extents.items():
            h = hashlib.sha256()
            size = 0
            for i,(group,count,ids) in enumerate(sorted(parts)):
                check(group==i,'extent gap')
                left = count*128
                for n in ids:
                    if not left:
                        break
                    check(n not in used,'duplicate block')
                    used.add(n)
                    f.seek(n*block)
                    data = f.read(min(left,block))
                    h.update(data)
                    left -= len(data)
                    size += len(data)
                check(not left,'short extent')
            expected[name] = (size,h.digest())
    return entries,expected, (path.stat().st_size//block-len(used))*block//1024


def compare(path, dump, small):
    entries, expected, free = reference(path,small)
    found = {}
    observed = []
    name = None
    with dump.open('rb') as f:
        while True:
            row = f.read(129)
            check(len(row)==129, 'incomplete guest transfer')
            tag = row[0]
            if tag < 4:
                observed.append(row[1+tag*32:33+tag*32])
            elif tag == 32:
                h.update(row[1:])
                size += 128
            else:
                check(tag in (16,255),'invalid tag')
                if name is not None:
                    check(name not in found,'duplicate guest file')
                    found[name] = size,h.digest()
                if tag==255:
                    check(not f.read(1),'unexpected extra records')
                    break
                name = row[1:13]
                size = 0
                h = hashlib.sha256()
    check(Counter(entries)==Counter(observed),f'directory mismatch {len(entries)} {len(observed)}')
    check(found.keys()==expected.keys(),f'file list mismatch {len(found)} {len(expected)}')
    for key in found:
        check(found[key]==expected[key],f'{key!r}: {found[key][0]} versus {expected[key][0]} bytes')
    return dict(files=len(found),entries=len(entries),bytes=sum(x[0] for x in found.values()),
                free_kib=free,users=sorted({k[0] for k in found}))


def session(sim,w,steps, *, timeout=50):
    t=Terminal(sim,w,command=[str(sim)])
    prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
    try:
        t.expect(prompt)
        for cmd,marker in steps:
            print(cmd,flush=True)
            t.type_command(cmd)
            if isinstance(marker, list):
                for pattern, keys in marker:
                    t.expect(pattern, timeout)
                    if keys:
                        os.write(t.master, keys.encode('ascii'))
            else:
                t.expect(marker,1800 if cmd.startswith('scan') else timeout)
            t.expect(prompt,50)
    finally:
        t.close()
        with (w/'console.log').open('ab') as f:
            f.write(t.data)


def testboot(w,kit):
    probes=[]
    scan=(ROOT/'tools/fixtures/linear-scan.mac').read_text()
    tail=(ROOT/'tools/fixtures/hbios103/large-tail.mac').read_text()
    for name,data in [('scan',scan),('scan4',scan.replace('DB 018H','DB 01FH')),('tail',tail),
                      ('rotest',(ROOT/'tools/fixtures/linear-ro.mac').read_text())]:
        probes.append((name+'.com',assemble(w,'z80asm',name,data,256)[0]))
    build(kit,w/'disks/drivea.dsk',probes)


def archives(w,sim,collection,images):
    result={}
    receipt=json.loads((collection/'receipt.json').read_text())
    for name in LARGE+SMALL:
        small=name in SMALL
        src=(images if small else collection)/(name+'.dsk')
        path=w/'disks/images'/(name+'.DSK')
        shutil.copyfile(src,path)
        before=digest(path)
        if not small:
            check(before==receipt[name]['sha256'],'snapshot receipt mismatch')
        start=monotonic()
        fmt='Z80HD' if small else 'Z80HDB'
        session(sim,w,[
            (f'config /set h hosthd {fmt}','Drive changed'),
            (f'mount h: {name}.dsk /ro','mounted read-only'),
            ('config /show',rf'H: +{fmt} +.*HOST +{name}\.DSK'),
            ('pip h:=a:banked.txt','DESTINATION DRIVE IS R/O'),
            (('scan4' if small else 'scan')+' h:','Scan complete'),
            ('big','62 KiB COM passed')])
        dump=w/'records.bin'
        r=compare(path,dump,small)
        dump.unlink()
        check(digest(path)==before,'archive changed')
        r.update(sha256=before,seconds=round(monotonic()-start,2))
        result[name]=r
        print('PASS',name,r,flush=True)
    return result


def switching(w,sim,results):
    names=list(zip('mnop',LARGE))
    def steps():
        for drive,name in names+[('e','GAMES')]:
            fmt='z80hdb' if name in LARGE else 'z80hd'
            yield f'config /set {drive} hosthd {fmt}','Drive changed'
            yield f'mount {drive}: {name}.dsk','mounted read-only'
        yield 'mount e: walnut.dsk','Mount refused'
        for drive,name in names+[('e','GAMES')]+names[::-1]:
            free=results[name]['free_kib']
            yield f'dir {drive}:*.zzz',f'{free}K FREE'
            yield f'stat {drive}:',f'{free}K'
        yield 'mount m: /u','offline'
        yield 'mount p: toronto.dsk','mounted read-only'
        yield 'dir p:*.zzz',str(results['TORONTO']['free_kib'])+'K FREE'
        yield 'mount p: missing.dsk','Mount refused'
        yield 'dir p:*.zzz',str(results['TORONTO']['free_kib'])+'K FREE'
        yield 'big','62 KiB COM passed'
    session(sim,w,steps())
    for name,r in results.items():
        check(digest(w/f'disks/images/{name}.DSK')==r['sha256'],'archive changed')


def boundaries(w,sim):
    from check_banked_large_usb import sample
    folder=w/'disks/images'
    sample(folder,'Z80HDB')
    disk=folder/'Z80HDB.DSK'
    with disk.open('r+b') as f:
        f.seek(32)
        entry=bytearray(32)
        entry[1:12]=b'EDGE    BIN'
        entry[12]=1
        entry[15]=1
        struct.pack_into('<HH',entry,16,511,512)
        f.write(entry)
        f.seek(65535*128)
        f.write(b'A'*128+b'B'*128)
    before=digest(disk)
    mount=[('config /set h hosthd z80hdb','Drive changed')]
    session(sim,w,mount+[
        ('mount h: z80hdb.dsk /ro','mounted read-only'),
        ('rotest','Host refused write'),
        ('scan h:','Scan complete'),
        ('pip h:=a:banked.txt','DESTINATION DRIVE IS R/O')])
    dump=w/'records.bin'
    print('PASS boundary read',compare(disk,dump,False),flush=True)
    dump.unlink()
    check(digest(disk)==before,'read-only image changed')
    with disk.open('rb') as f:
        expected=hashlib.sha256()
        for _ in range(511):
            expected.update(f.read(1048576))
        expected.update(f.read(1048576-128))
        expected.update(b'Z'*128)
    session(sim,w,mount+[
        ('mount h: z80hdb.dsk','mounted read/write'),
        ('tail','Last record updated'),
        ('big','62 KiB COM passed')])
    with disk.open('rb') as f:
        f.seek(-16384,2)
        check(f.read()==b''.join(bytes([i])*128 for i in range(127))+b'Z'*128,'last block')
    check(digest(disk)==expected.hexdigest(),'unexpected changes outside final record')
    print('PASS final record and complete image',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('kit','sim','collection','images','output'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    w=args.output.resolve()
    w.mkdir()
    (w/'disks/images').mkdir(parents=True)
    testboot(w,args.kit.resolve())
    sim=args.sim.resolve()
    os.environ['CPMSIM_WRITABLE']='Z80HDB.DSK'
    boundaries(w,sim)
    results=archives(w,sim,args.collection,args.images)
    (w/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    switching(w,sim,results)
    from check_banked_large_usb import sample
    media=[('b','HOST','MMI008'),('c','HOSTHD','HD1K'),('i','HOSTHD','HD512')]
    steps=[]
    for d,kind,fmt in media:
        sample(w/'disks/images',fmt)
        steps.extend([(f'config /set {d} {kind} {fmt}','Drive changed'),
                      (f'mount {d}: {fmt}.dsk','mounted read-only'),
                      (f'type {d}:readme.txt',fmt+' USB test disk')])
    session(sim,w,steps+[('config /set h hosthd z80hdb','Drive changed'),
                         ('mount h: walnut.dsk','mounted read-only'),
                         ('config /save','Drive assignments saved')])
    session(sim,w,[('config /show','H: +Z80HDB +512 MiB +HOST +Empty'),
                   ('mount h: toronto.dsk','mounted read-only'),
                   ('stat h:',str(results['TORONTO']['free_kib'])+'K'),('big','62 KiB COM passed')])
    print('PASS archive content, read-only protection, multi-drive switching and 62 KiB')
