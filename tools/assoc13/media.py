"""Run the actual shipping-layout images with a test document and a three-level caller."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from check_banked_hbios_62k import Terminal, SIZE, ide_header
from romwbw_media import DISKDEFS

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('media', type=Path)
parser.add_argument('work', type=Path)
parser.add_argument('platform', choices=['cpmsim', 'romwbw'])
parser.add_argument('k', type=int, choices=[62,63])
parser.add_argument('--session', action='store_true')
parser.add_argument('--dri', type=Path, help='Original DRI SUBMIT for session checks')
parser.add_argument('--display', action='store_true',
                    help='exercise the combined MMS and DEC build on disposable 63K media')
args = parser.parse_args()
if args.display and args.k != 63:
    parser.error('the selectable display needs the 63K MMS profile')
if not __debug__:
    parser.error('enable assertions')
rom = args.platform == 'romwbw'
k = args.k
env = Path(os.environ['ECP_PLATFORM']).resolve()
image = args.media/('Banked-Boot.img' if rom else
                    ('disks/drivea.dsk' if k==63 else '62/disks/drivea.dsk'))
w = args.work.resolve()
(w/'disks/images').mkdir(parents=True)
(w/'diskdefs').write_text(DISKDEFS)
with image.open('rb') as f:
    (w/'boot.img').write_bytes(f.read(SIZE))
print('Input SHA256',hashlib.sha256(image.read_bytes()).hexdigest(),flush=True)
def cpm(a,b):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',a,b],
                   cwd=w,check=True)
for name in ('ecp.com','config.com','shell.rsx','help.lbr'):
    cpm('0:'+name,name)
assert b'ASSOC   ' in (w/'help.lbr').read_bytes()
assert b'/ASSOC' in (w/'config.com').read_bytes()
shutil.copyfile(ROOT/'sdk/banked/shell/shell.inc',w/'shell.inc')
program=(ROOT/'tools/shell13/nest.mac').read_text().replace("3,'BIG'","8,'EDGE.BIN'")
if args.session:
    program=program.replace('        CALL SHEXIT',"""        LD DE,2
        LD C,238
        CALL 5
        LD A,L
        AND 15
        ADD A,48
        LD E,A
        LD C,2
        CALL 5
        CALL SHEXIT""")
    shutil.copyfile(ROOT/'tools/assoc13/waitio.mac',w/'waitio.mac')
    subprocess.run(['z80asm','-fb','-owaitio.com','waitio.mac'],cwd=w,check=True)
    cpm('waitio.com','0:waitio.com')
    chain=';'.join(['T.CHK']*4)
    budget=program.replace("8,'EDGE.BIN'",f"{len(chain)},'{chain}'").replace("4,'NEST'","6,'BUDGET'")
    (w/'budget.mac').write_text(budget)
    subprocess.run(['z80asm','-fb','-obudget.com','budget.mac'],cwd=w,check=True)
    cpm('budget.com','0:budget.com')
    if not args.dri or hashlib.sha256(args.dri.read_bytes()).hexdigest() != (
            '58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c'):
        parser.error('--session requires --dri with original DRI SUBMIT.COM')
    cpm(str(args.dri.resolve()),'0:dri.com')
    cpm('0:dri.com','original.com')
    assert (w/'original.com').read_bytes()==args.dri.read_bytes()
    for name,body in [('equal','DRI CHILD\r\nT.CHK'),('child','T.CHK'),('same','SUBMIT CHILD\r\nT.CHK')]:
        (w/'script').write_bytes((body+'\r\n').encode()+bytes([26]))
        cpm('script','0:'+name+'.sub')
    # Print '#' and the low nibble of the execution allowance after dispatch.
    (w/'tick.com').write_bytes(bytes.fromhex(
        '0e 02 1e 23 cd 05 00 11 02 00 0e ee cd 05 00 7d e6 0f c6 30 5f 0e 02 cd 05 00 c3 00 00'))
    cpm('tick.com','0:tick.com')
(w/'nest.mac').write_text(program)
subprocess.run(['z80asm','-fb','-onest.com','nest.mac'],cwd=w,check=True)
cpm('nest.com','0:nest.com')
(w/'edge.bin').write_bytes(b'profile probe')
cpm('edge.bin','4:edge.bin')
if args.session:
    for file in ('edge.bin','launch.go','t.chk','limit.cap'):
        cpm('edge.bin','0:'+file)
if rom:
    with (w/'session.ide').open('wb') as f,image.open('rb') as stock:
        raw=(w/'boot.img').read_bytes()
        f.write(ide_header(raw,16))
        f.write(raw)
        stock.seek(SIZE)
        shutil.copyfileobj(stock,f)
    sim=env/'RC2014/rc2014-usb'
    command=[str(sim),'-b','-a','-f','-r',str(sim.parent/'RCZ80_std.rom'),'-i','session.ide']
else:
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=env/'Banked-linear/cpmsim'
    command=[str(sim)]
t=Terminal(sim,w,command=command)
timeout=240 if rom else 30
def visible(start=0):
    return re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]',b'',t.data[start:]) if args.display else t.data[start:]
def prompt(du):
    if args.display:
        assert du in ('A0', 'A4')
        t.expect(du+r' [^\r\n>]*>  (?: |\r)?'+du+r' [^\r\n>]*> ',timeout)
        return
    t.expect(r'\r'+du+r'[^\r\n]*>  \r'+du+r'[^\r\n]*> ',timeout)
def test(cmd,*markers,du='A0'):
    print(cmd,flush=True)
    t.type_command(cmd)
    for mark in markers:
        t.expect(re.escape(mark), timeout)
    prompt(du)
def session():
    from binascii import crc_hqx
    from contextlib import contextmanager
    @contextmanager
    def damaged():
        path=w/('session.ide' if rom else 'disks/drivea.dsk')
        off=0x9b80+(1024+(120*512 if k==62 else 0) if rom else 0)
        with path.open('r+b',buffering=0) as media:
            media.seek(off)
            data=media.read(512)
            assert len(data)==512 and crc_hqx(data,65535)==0
            try:
                media.seek(off+511)
                media.write(bytes([data[-1]^1]))
                yield
            finally:
                media.seek(off)
                media.write(data)
                media.seek(off)
                assert media.read(512)==data
    test('config /assoc go c nest','Association saved')
    test('config /assoc chk c tick','Association saved')
    test('config /assoc cap c budget','Association saved')
    for cmd in ('submit equal','submit same'):
        start=len(t.data)
        test(cmd,'#1')
        assert t.data[start:].count(b'#')==1
    t.type_command('menu')
    t.expect('P pause, X exit',timeout)
    os.write(t.master,b'p')
    prompt('A0')
    start=len(t.data)
    with damaged():
        test('ver /v','SH IO')
    assert b'TPA available:' not in visible(start)
    test('wake','Shell request refused')
    print('Pending failure',flush=True)
    t.type_command('launch.go;waitio;edge.bin;echo STRAY')
    t.expect('Push 1',timeout)
    t.expect('FAULT WINDOW',timeout)
    start=len(t.data)
    with damaged():
        os.write(t.master,b'x')
        t.expect('SH IO',timeout)
        prompt('A0')
    test('ver /v',f'TPA available: {k}K')
    for marker in (b'> STRAY',b'Push 2',b'Pop ',b'64512',b'KiB COM passed'):
        assert marker not in visible(start)
    test('rsx unload shll','RSX updated')
    test('rsx load shell','RSX updated')
    start=len(t.data)
    test('limit.cap','Push 1','Push 2','Push 3','ECP budget','Pop 30','Pop 20','Pop 10')
    assert t.data[start:].count(b'#')==3
    test('launch.go;echo TYPED;echo SECOND','Push 1','> TYPED','> SECOND','Push 2','Push 3',
         'PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed',
         'Pop 32','Pop 22','Pop 12')
    assert visible().count(b'SH IO') == 3 and b'NEST FAILED' not in visible()

try:
    if rom:
        t.expect('Boot \\[H=Help\\]:',timeout)
        time.sleep(.8)
        os.write(t.master,b'2')
        time.sleep(.5)
        os.write(t.master,b'\r')
        t.expect('Enter = auto',timeout)
        os.write(t.master,b'\r' if k==63 else b'6')
        t.expect('63K / qualified RCZ80' if k==63 else '62K / manual',timeout)
    prompt('A0')
    test('ver /v',f'TPA available: {k}K')
    if args.display:
        if rom:
            test('assign m:=md0:', 'M:=MD0:0')
            test('assign m:=', 'M:=')
            test('mmsinit', 'MMS active')
        free = 'Free bytes ' + ('0003BD00h' if rom else '0001DD80h')
        test('mmsfree', free)
        test('monitor dec', 'DEC console, TCAP 2.0')
    test('config /help','/ASSOC')
    test('config /show','A:')
    test('rsx load shell','RSX updated')
    name='max62' if rom and k==62 else 'big'
    test('config /assoc bin c '+name,'Association saved')
    if args.session:
        session()
    else:
        test('a4:',du='A4')
        test('nest','Push 1','Push 2','Push 3',
             'PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed',
             'Pop 3','Pop 2','Pop 1',du='A4')
        test('a0:')
    test('rsx unload shll','RSX updated')
    if args.display:
        test('monitor', 'DEC')
        test('monitor basic', 'Basic console')
        test('mmsfree', free)

    print('PASS',args.platform,k)
finally:
    t.close()
    (w/'console.serial').write_bytes(t.data)
