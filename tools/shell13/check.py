"""Run one shell qualification case against private disposable media."""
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
from check_banked_hbios_62k import Terminal, SIZE, ide_header, PROMPT
from romwbw_media import DISKDEFS

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('image', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('emulator', type=Path)
parser.add_argument('k', type=int, choices=(62,63))
parser.add_argument('--rom', type=Path)
parser.add_argument('--ecp', action='store_true', help='run the focused ECP suite')
parser.add_argument('--extended', action='store_true')
parser.add_argument('--dri-only', action='store_true')
parser.add_argument('--dri', type=Path, help='original 1,280-byte CP/M 2.2 SUBMIT.COM')
args = parser.parse_args()
if args.ecp and (args.extended or args.dri):
    parser.error('use a separate output directory for the ECP suite')
if args.dri_only and (not args.dri or args.extended or args.ecp):
    parser.error('--dri-only requires --dri and no other suite')
if not __debug__:
    parser.error('tests require assertions')
rom = bool(args.rom)
k = args.k
w = args.output.resolve()
w.mkdir(parents=True)
(w/'disks/images').mkdir(parents=True)
(w/'diskdefs').write_text(DISKDEFS)
with args.image.open('rb') as f:
    (w/'boot.img').write_bytes(f.read(SIZE))
print('Input SHA256',hashlib.sha256(args.image.read_bytes()).hexdigest(),flush=True)
def cpm(*args):
    subprocess.run([args[0],'-T','raw','-f','bettercpm-romwbw','boot.img',*args[1:]],cwd=w,check=True)

if rom and k==62:
    from banked_mms import module
    (w/'mmsfree.com').write_bytes(module(w,'free',256)[0])
    cpm('cpmcp','mmsfree.com','0:mmsfree.com')

edge = 'MAX62' if rom and k==62 else 'BIG'
cpm('cpmcp','0:'+edge+'.COM','edge.bin')
assert (w/'edge.bin').stat().st_size == k*1024
shutil.copyfile(ROOT/'sdk/banked/shell/shell.inc',w/'shell.inc')
for name in ['nest','probe','length','depth']+(['hold','drop','asksh','limit','vanish','xchain','exitnow'] if args.extended else []):
    source = 'nest' if name in ('length','depth') else name
    text = (Path(__file__).parent/(source+'.mac')).read_text() if name not in ('drop','vanish','xchain','exitnow') else ''
    if name=='drop':
        text="""        ASEG
        ORG 100H
        CALL SHLOOK
        JP C,0
        LD B,4
        LD C,240
        CALL 5
        JP 0
        INCLUDE shell.inc
        END
"""
    elif name in ('vanish','xchain','exitnow'):
        line={'vanish':'ERA VANISH.COM','xchain':'SUBMIT READ','exitnow':'ECHO GoodBye'}[name]
        text=(Path(__file__).parent/'nest.mac').read_text().replace("4,'NEST'",f"{len(line)},'{line}'")
        if name=='exitnow':
            text=text.replace('JR NZ,BACK','JP NZ,0')
    elif name == 'length':
        text = text.replace("4,'NEST'", "125,'ECHO LONGLINE'\n        DS 112,65")
    elif name == 'depth':
        text = text.replace("4,'NEST'", "5,'DEPTH'").replace("3,'BIG'", "4,'MENU'")
    else:
        text = text.replace("3,'BIG'", f"{len(edge)},'{edge}'")
    (w/(name+'.mac')).write_text(text)
    subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],cwd=w,check=True)
    cpm('cpmcp',name+'.com','0:'+name+'.com')
(w/'join.sub').write_bytes(b'NEST\r\nECHO BATCHDONE\r\n\x1a')
cpm('cpmcp','join.sub','0:JOIN.SUB')
if args.extended:
    (w/'read.sub').write_bytes(b'XSUB\r\nASKSH\r\nYES\r\nECHO READEND\r\n\x1a')
    cpm('cpmcp','read.sub','0:READ.SUB')
    cpm('cpmcp','nest.com','7:DUCHECK.COM')
if args.dri:
    digest = '58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c'
    assert hashlib.sha256(args.dri.read_bytes()).hexdigest()==digest
    cpm('cpmcp',args.dri.resolve(),'0:DRI.COM')
    cpm('cpmcp','0:DRI.COM','dri.bin')
    assert (w/'dri.bin').read_bytes()==args.dri.read_bytes()
    subprocess.run(['z80asm','-fb','-oescape.com',Path(__file__).parent/'escape.mac'],cwd=w,check=True)
    cpm('cpmcp','escape.com','0:escape.com')
    (w/'old.sub').write_bytes(b'NEST\r\nECHO DRI-END\r\n\x1a')
    cpm('cpmcp','old.sub','0:OLD.SUB')
if args.ecp:
    study=ROOT/'docs/engineering/evidence/2026-12-26-ecp-loader-gap'
    for name in ('ecp','on','off'):
        fixture=(study/(name+'.mac')).read_text()
        if name=='ecp' and edge=='MAX62':
            fixture=fixture.replace("DB 3,'BIG'", "DB 5,'MAX62'")
        (w/(name+'.mac')).write_text(fixture)
        subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],cwd=w,check=True)
        cpm('cpmcp',name+'.com','0:'+name+'.com')
    text=(Path(__file__).parent/'nest.mac').read_text().replace("4,'NEST'","5,'ECALL'").replace("3,'BIG'","6,'RUNMAX'")
    (w/'ecall.mac').write_text(text)
    subprocess.run(['z80asm','-fb','-oecall.com','ecall.mac'],cwd=w,check=True)
    cpm('cpmcp','ecall.com','0:ecall.com')
sim=args.emulator.resolve()
if rom:
    with (w/'session.ide').open('wb') as f,args.image.open('rb') as stock:
        raw=(w/'boot.img').read_bytes()
        f.write(ide_header(raw,16))
        f.write(raw)
        stock.seek(SIZE)
        shutil.copyfileobj(stock,f)
    command=[str(sim),'-b','-a','-f','-r',str(args.rom.resolve()),'-i','session.ide']
else:
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    command=[str(sim)]
t=Terminal(sim,w,command=command)
timeout=600 if rom else 15
def expect(text):
    t.expect(re.escape(text),timeout)
def prompt():
    t.expect(PROMPT,timeout)
def send(cmd,*markers):
    print(cmd,*markers,flush=True)
    t.type_command(cmd)
    for marker in markers:
        expect(marker)
    prompt()
def key(c,marker):
    print('Key',repr(c),marker,flush=True)
    for byte in c.encode():
        os.write(t.master,bytes([byte]))
        if rom and len(c)>1 and byte!=13:
            expect(chr(byte))
    if marker:
        expect(marker)
    else:
        prompt()
try:
    if rom:
        expect('Boot [H=Help]:')
        time.sleep(.8)
        os.write(t.master,b'2')
        time.sleep(.5)
        os.write(t.master,b'\r')
        expect('Enter = auto')
        os.write(t.master,b'\r' if k==63 else b'6')
        expect('63K / qualified RCZ80' if k==63 else '62K / manual')
    prompt()
    version=f'TPA available: {k}K'
    send('ver /v',version)
    if rom and k==63:
        send('assign m:=md0:','M:=MD0:0')
        send('assign m:=','M:=')
        send('mmsinit','MMS active')
    memory='239.25 KiB' if rom else '119.375 KiB'
    if k==63:
        send('stat mem',memory)
    elif rom:
        send('mmsfree','MMS unavailable')
    send('menu','Shell unavailable')
    send('rsx load shell','RSX updated')
    send('wake','Shell request refused')
    send('probe','Limits and stale token passed','Shell cancelled')
    big='PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed'
    chain=['Push 2','Push 3',big,'Pop 3','Pop 2','Pop 1']
    if args.ecp:
        send('on','CONTROL OK')
        send('ecall','Push 1','Push 2','Push 3','RESOLVER>',big,'Pop 3','Pop 2','Pop 1')
        send('off','CONTROL OK')
        send('rsx unload shll','RSX updated')
        if k==63:
            send('stat mem',memory)
        assert t.data.count(b'RESOLVER>')==1
        assert t.data.count(b'Shell cancelled')==1
        print('PASS ECP',k)
        sys.exit(0)
    if args.dri:
        send('dri old','Push 1','DRI-END',*chain)
        send('probe;nest','Limits and stale token passed','Shell cancelled','Push 1',*chain)
        t.type_command('escape')
        expect('Ctrl-C now ')
        key('\x03','Shell cancelled')
        prompt()
        assert b'Unexpected return' not in t.data
        send('nest;rsx shell.rsx r','Push 1','RSX rejected',*chain)
    if args.dri_only:
        send('rsx unload shll','RSX updated')
        assert t.data.count(b'Shell cancelled')==3
        assert b'FAILED' not in t.data
        print('PASS DRI',k)
        sys.exit(0)
    send('nest;rsx unload shll','Push 1','RSX rejected',*chain)
    send('submit join','Push 1','BATCHDONE',*chain)
    send('depth','Push 3','Shell unavailable','Pop 3','Pop 2','Pop 1')
    send('length','Push 1','LONGLINE'+'A'*112,'Pop 1')
    menu='Menu (number, P pause, X exit) '
    files='Files (number, P pause, X exit) '
    t.type_command('menu')
    expect(menu)
    key('1',files)
    key('1','Command before filename: ')
    key('echo\r','*1 ')
    expect(files)
    key('p',None)
    send('rsx unload shll','RSX rejected')
    t.type_command('wake')
    expect(files)
    key('x',menu)
    key('p',None)
    send('shclear')
    send('shclear')
    send('wake','Shell request refused')
    send('rsx unload shll','RSX updated')
    send(edge.lower(),big)
    send('ver /v',version)
    if k==63:
        send('stat mem',memory)
    if args.extended:
        send('rsx load shell','RSX updated')
        send('limit','65535 grants, rollover refused')
        send('rsx unload shll','RSX updated')
        send('rsx load shell','RSX updated')
        send('hold','Held, copy refused, callback delivered once','Shell cancelled')
        send('shclear')
        send('rsx unload shll','RSX rejected')
        send('drop')
        send('a7:ducheck','Push 1',*chain)
        send('exitnow','Push 1','Shell cancelled')
        t.type_command('vanish')
        expect('VANISH.COM - Erase? Y/N')
        key('Y','Shell cancelled')
        prompt()
        send('xchain','Push 1','XSUB record verified','READEND','Pop 1')
        send('rsx unload shll','RSX updated')
    assert b'FAILED' not in t.data and b'SH IO' not in t.data
    assert t.data.count(b'Shell cancelled')==1+3*args.extended+2*bool(args.dri)
    print('PASS',k)
finally:
    t.close()
    (w/'console.log').write_bytes(t.data)
