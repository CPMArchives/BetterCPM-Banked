"""Offline replacement on raw build_banked_13 output. Only boots private copies."""
import argparse
import json
from hashlib import sha256
import build_banked_commands as commands
import os
from pathlib import Path
import subprocess
import sys
import time
from tempfile import TemporaryDirectory

from banked_ccp_media import SIZE, SLOT, ROOT
from check_banked_cpx import Terminal, ide_header, check
import test_banked_warm_iobyte as warm

CLI = [sys.executable, '-B', ROOT/'tools/build_banked_commands.py']


def boot(work, raw, sim, rom, k, mms, damaged=False):
    cmd = [str(sim)]
    boot = work/'a.dsk'
    boot.write_bytes(raw[:SIZE])
    warm.prepare(work, boot)
    if rom:
        data = boot.read_bytes()
        (work/'session.ide').write_bytes(ide_header(data)+data)
        cmd += ['-b','-a','-f','-r',str(rom),'-i','session.ide']
    else:
        (work/'disks/images').mkdir(parents=True)
        boot.rename(work/'disks/drivea.dsk')
    t = Terminal(sim, work, command=cmd)
    try:
        if rom:
            t.expect(r'Boot \[H=Help\]:',60)
            time.sleep(.45)
            os.write(t.master,b'2')
            time.sleep(.25)
            os.write(t.master,b'\r')
            t.expect('Enter = auto',30)
            os.write(t.master,b'6' if k==62 else b'\r')
            t.expect(f'{k}K /',30)
        t.expect('Enter: boot',40)
        os.write(t.master,b'\r')
        if damaged:
            t.expect('CCP failed',30)
            t.expect('Verify|erify',10)
            return
        t.expect('Mini CCP 1',30)
        prompt = 'mini A0# '
        if mms and not rom:
            t.expect('MMS active')
        t.expect(prompt)
        def run(line, marker):
            print(line,flush=True)
            for ch in line:
                os.write(t.master,ch.encode())
                t.expect(ch)
            os.write(t.master,b'\r')
            t.expect(marker,30)
            t.expect(prompt,30)
        check(b'missing or invalid' not in t.data, 'cold guard failed')
        os.write(t.master, bytes([3]))
        t.expect(prompt)
        run('DIRECT','VISIBLE')
        if mms and rom:
            run('assign m:=md0:', 'MD0')
            run('assign m:=','M:=')
            run('mmsinit','MMS active')
        run('max62' if rom and k==62 else 'big',
            'PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed')
        for name in ('DIRECT','ZERO','SETIO','SELECTX','OBSERVE','SILENT','OBSERVE'):
            run(name,'BYTE BD' if name=='OBSERVE' else 'VISIBLE')
        run('NOSUCH','No such program')
    finally:
        t.close()
        print(repr(t.data[-650:]),flush=True)


def trial(args, work):
    rc = args.rom
    image = args.image
    original = image.read_bytes()
    default = work/'default.ccp'
    mini = work/'mini.ccp'
    installed = work/'mini.img'
    restored = work/'restored.img'
    def cli(*argv):
        subprocess.run([*CLI,*argv],check=True)
    cli('extract',image,default)
    cli('mini',mini,*(['--dual'] if rc else []))
    cli('install',image,mini,installed)
    cli('install',installed,default,restored)
    raw = installed.read_bytes()
    check(restored.read_bytes()==original,'round trip')
    # Independent contiguous ranges from the selector map. The last
    # three fallback sectors begin at physical 239 and end mid-sector.
    start = 0xf180
    shared = 7296
    alt = 239*512
    expected = bytearray(original)
    package = mini.read_bytes()
    expected[start:start+SLOT] = package[:SLOT]
    saved = original[start:start+SLOT]
    if rc:
        expected[alt:alt+1408] = package[SLOT+shared:]
        saved += original[start:start+shared]+original[alt:alt+1408]
    check(saved==default.read_bytes() and expected==raw, 'incorrect slot mapping')
    del expected
    broken = bytearray(raw)
    broken[start] ^= 1
    check(commands.install(broken, saved)==original, 'damaged CCP recovery')
    badcore = bytearray(raw)
    badcore[0x8080:0x84c0] = bytes(1088)
    invalid = commands.package(bytes(3)+package[3:SLOT-2])
    cases = [(badcore,package), (raw,package[:-1]), (raw,invalid+package[SLOT:]),
             (raw,bytes([package[0]^1])+package[1:])]
    if rc:
        cases.extend([(raw,package[:SLOT]), (raw,package[:SLOT]+saved[SLOT:])])
    for disk, bad in cases:
        try:
            commands.install(disk,bad)
        except ValueError:
            continue
        raise AssertionError('invalid replacement accepted')
    del cases, badcore
    for damaged, data in [(True,broken),(False,raw)]:
        folder = work/('damaged' if damaged else 'installed')
        folder.mkdir()
        boot(folder,data,args.sim.resolve(),rc,args.tpa,args.mms,damaged)
    sim = args.sim.resolve()
    opts = ['--tpa',str(args.tpa)]
    warm_image = restored
    if rc:
        opts += ['--rom',str(rc),'--dual']
        if args.mms:
            opts += ['--mms']
        warm_image = work/'warm.ide'
        warm_image.write_bytes(ide_header(original[:SIZE])+original[:SIZE])
    if args.tpa==62 or (rc and not args.mms):
        opts += ['--hide']
    warm.run(sim,warm_image,rc,args.tpa)
    subprocess.run([sys.executable,'-B',ROOT/'tools/check_banked_cpx.py',
                    restored,sim,*opts],check=True)
    print(json.dumps(dict(original=sha256(original).hexdigest(),
                          installed=sha256(raw).hexdigest(),
                          default=sha256(saved).hexdigest(),
                          mini=sha256(package).hexdigest(),
                          tpa=args.tpa*1024, mms=args.mms, result='pass')))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('image',type=Path)
    p.add_argument('sim',type=Path)
    p.add_argument('--rom',type=Path)
    p.add_argument('--tpa',type=int,choices=(62,63),default=63)
    p.add_argument('--mms',action='store_true')
    args=p.parse_args()
    if args.rom:
        args.rom=args.rom.resolve()
    with TemporaryDirectory() as tmp:
        trial(args,Path(tmp))
