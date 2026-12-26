from pathlib import Path
import os, sys, re, subprocess, time, tempfile
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path[:0]=[str(root/'tools'),str(root/'sdk/banked')]
from banked_mms import module
from check_banked_calls import assemble
from romwbw_media import DISKDEFS,SIZE
from test_romwbw_system import Terminal
from leaf import package
lab,images=map(lambda s:Path(s).resolve(),sys.argv[1:3])
case=sys.argv[3]
provider=Path(sys.argv[4])
rc=case.endswith('r')
assert case in ('cp','r')
def run(w):
    (w/'disks/images').mkdir(parents=True)
    disk=w/('session.ide' if rc else 'disks/drivea.dsk')
    raw=(images/('Banked-USB.ide' if rc else 'disks/drivea.dsk')).read_bytes()
    off=1024 if rc else 0
    vol=raw[off:off+SIZE]
    fixed=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
    assert len(fixed)<=512 and vol[0xd580:0xd780]==fixed.ljust(512,b'Z')
    (w/'boot.img').write_bytes(vol)
    (w/'diskdefs').write_text(DISKDEFS)
    def add(n,data):
        (w/n).write_bytes(data)
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',n,'0:'+n],cwd=w,check=True)
    def asm(n,s,o=256):return assemble(w,'z80asm',n,s,o)[0]
    data=(provider/('rc.dat' if rc else 'cp.dat')).read_bytes()
    load=asm('on','''        ASEG
        ORG 100H
        LD DE,1000H
        LD BC,0DF0H
        CALL 5
        OR A
        LD DE,OK
        JR Z,SHOW
        LD DE,BAD
SHOW:   LD C,9
        CALL 5
        JP 0
OK:     DB 'INSTALLED$'
BAD:    DB 'DECLINED$'
        END
''').ljust(0xf00,bytes(1))
    add('ton.com',load+data)
    add('tbad.com',load+data[:-1]+bytes([data[-1]^1]))
    add('tquery.com',asm('query',(here/'probe.mac').read_text()))
    sdk=root/'sdk/banked'
    source=(sdk/'mms/map.mac').read_text()
    for file in ['mms.inc','calls.inc']:
        source=source.replace('        INCLUDE '+file,(sdk/'mms'/file).read_text())
    add('map.com',asm('map',source))
    add('counter.rsx',package('COUNTER','TICK',asm('counter',(sdk/'counter.mac').read_text(),0),1))
    add('ticktest.com',asm('ticktest',(sdk/'client.mac').read_text()))
    print(case,len(fixed),flush=True)
    packed=(w/'boot.img').read_bytes()
    assert packed[:131072]==vol[:131072]
    disk.write_bytes(raw[:off]+packed+raw[off+SIZE:])
    cmd=[str(lab/'rc2014-usb'),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',disk.name] if rc else [str(lab/'cpmsim')]
    t=Terminal(cmd[0],w,command=cmd)
    prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
    def send(line,mark='',active=False):
        start=len(t.data)
        t.type_command(line)
        t.expect(mark+'|FAILED|DECLINED',100)
        t.expect(r'ROOT\]> _ (?:\r)?A0 \[ROOT\]> ',25)
        b=bytes(t.data[start:])
        clean=re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]',b'',b)
        print(line,repr(clean[-96:]),flush=True)
        assert mark.encode() in clean
        if line=='tquery' and active:
            assert b'\x1b[6;11HX\x1b[6;12HY\x1b[6;13H' in b and b'\x1b[0;7mZ' in b and b'\x1b[8;14HW' in b
    try:
        if rc:
            t.expect('Boot .*Help.*:',30)
            time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
            t.expect('Enter = auto');os.write(t.master,b'\r')
        t.expect(prompt,200)
        if rc:
            send('mmsinit','Storage unverified')
            send('assign m:=md0:')
            send('mmsinit','MD0 assigned')
            send('assign m:=')
            send('mmsinit','MMS active')
        free='%08Xh' % (244992 if rc else 122240)
        send('mmsfree',free)
        send('tquery','ABSENT')
        send('tbad','DECLINED')
        send('ton','INSTALLED')
        send('tquery','PAIRED',True)
        send('rsx load counter','RSX updated')
        send('ticktest','01 counter')
        send('map','ASM SDK PASS')
        send('big','64512 through FCFFh')
        send('over','FILE WILL NOT FIT')
        send('ticktest','02 counter')
        send('rsx unload tick','RSX updated')
        send('ticktest','Service unavailable')
        send('tquery','PAIRED',True)
        send('monitor basic','Basic console')
        send('tquery','ABSENT')
        send('ton','INSTALLED')
        send('tbad','DECLINED')
        send('tquery','ABSENT')
        send('mmsfree',free)
        send('monitor','Basic console')
        print('PASS',case)
    finally:
        t.close()
        (images/(case+'.log')).write_bytes(t.data)
with tempfile.TemporaryDirectory() as tmp:run(Path(tmp))
