from pathlib import Path
import os, sys, re, subprocess, time, tempfile
if not __debug__:
    raise SystemExit('Run with assertions enabled')
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path[:0]=[str(root/'tools'),str(root/'sdk/banked')]
from banked_mms import module
from check_banked_calls import assemble
from romwbw_media import DISKDEFS,SIZE
from test_romwbw_system import Terminal
from leaf import group, package
lab,images=map(lambda s:Path(s).resolve(),sys.argv[1:3])
case=sys.argv[3]
provider=Path(sys.argv[4])
mode=sys.argv[5] if len(sys.argv)>5 else 'switch'
assert mode in ('switch','limits','coexist') and len(sys.argv)<=6
limits=mode!='switch'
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
    data=(provider/('rcansi.dat' if rc else 'cpansi.dat')).read_bytes()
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
    vt=(provider/('rcvt52.dat' if rc else 'cpvt52.dat')).read_bytes()
    add('tvt.com',load[:1]+bytes([1])+load[2:]+vt)
    add('tundo.com',load[:1]+bytes([2])+load[2:]+data)
    add('tbad.com',load+data[:-1]+bytes([data[-1]^1]))
    add('tquery.com',asm('query',(here/'probe.mac').read_text().replace('        INCLUDE tcap2.inc',(root/'src/utilities/common/tcap2.inc').read_text())))
    sdk=root/'sdk/banked'
    source=(sdk/'mms/map.mac').read_text()
    for file in ['mms.inc','calls.inc']:
        source=source.replace('        INCLUDE '+file,(sdk/'mms'/file).read_text())
    add('map.com',asm('map',source))
    add('counter.rsx',package('COUNTER','TICK',asm('counter',(sdk/'counter.mac').read_text(),0),1))
    add('ticktest.com',asm('ticktest',(sdk/'client.mac').read_text()))
    if limits:
        code=asm('leaf',(sdk/'counter.mac').read_text().replace('HL,52','HL,436'),0)
        modules=[bytes(package('PLUGIN'+i,'ZZZ'+i,code,1,large=True)) for i in 'ABCDEFGH']
        add('seven.rsx',group(modules[:7]))
        add('badcap.rsx',package('BADCAP','TCAP',code,1,major=2,large=True))
        add('badmon.rsx',package('BADMON','MCON',code,1,large=True))
        add('guard.com',asm('guard',f'PLATFORM EQU {32 if rc else 2}\n'+(here/'guard.mac').read_text().replace('        INCLUDE tcap2.inc',(root/'src/utilities/common/tcap2.inc').read_text())))
        add('eight.rsx',modules[7])
        add('last.com',asm('last',(sdk/'client.mac').read_text().replace("'TICK'","'ZZZG'")))
        add('legacy.com',asm('legacy',"""        ASEG
        ORG 0100H
        CALL T2_OPEN
        LD DE,BAD
        OR A
        JR NZ,SHOW
        LD DE,OK
SHOW:   LD C,9
        JP 5
BAD:    DB 'FAILED$'
OK:     DB 'DIRECT ABI OPEN$'
"""+(root/'src/utilities/common/tcap2.inc').read_text()+'\n        END\n'))
    if mode=='coexist':
        for i,name in enumerate(('claim','release','describe')):
            add(name+'.com',asm(name,f'MODE EQU {i}\n'+(here/'owner.mac').read_text()))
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
        t.expect(mark+'|FAILED|DECLINED|ABSENT|RSX rejected',240)
        t.expect(r'ROOT\]> [_ ] (?:\r)?A0 \[ROOT\]> ',25)
        b=bytes(t.data[start:])
        clean=re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]',b'',b)
        print(line,repr(clean[-96:]),flush=True)
        assert mark.encode() in clean
        if line=='rsx list':
            for service in (b'TCAP 2.0',b'MCON 1.0',b'NDR  ',*[('ZZZ'+i+' 1.0').encode() for i in 'ABCDEFG']):
                assert service in clean, (service, clean[-600:])
        if line=='stat mem' or line=='config /show':
            assert ('Free bytes %d' % (244992 if rc else 122240)).encode() in clean
        if line=='tquery' and active:
            plain=b.replace(b'\x1b[0m',b'')
            assert b'\x1b[6;11HX\x1b[6;12HY\x1b[6;13H' in plain and b'\x1b[8;14HW' in plain
            if 'VT52' in mark:
                depth=re.search(rb'XY([0-9A-F]{4})WPAIRED',clean)[1]
                os_depth,bdos_depth=bytes.fromhex(depth.decode())
                assert 0<os_depth<256 and 0<bdos_depth<64
                print('stack bytes',os_depth,bdos_depth,flush=True)
            if 'ANSI' in mark:
                assert b'\x1b[0;7mZ' in b
    try:
        if rc:
            t.expect('Boot .*Help.*:',30)
            time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
            t.expect('Enter = auto');os.write(t.master,b'\r')
        t.expect(prompt,420)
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
        send('tquery','PAIRED ANSI',True)
        if mode=='coexist':
            send('rsx load seven','RSX updated')
            send('describe','TEN SERVICES')
            send('rsx list','ZZZG 1.0')
            send('stat mem','Maximum loadable COM: 64512 bytes')
            send('config /show','Managed bytes')
            send('tquery','PAIRED ANSI',True)
            send('last','01 counter')
            send('claim','FOREIGN SET')
            send('tquery','ABSENT')
            send('tvt','DECLINED')
            send('release','FOREIGN PRESERVED')
            send('tvt','INSTALLED')
            send('tquery','PAIRED VT52',True)
            send('last','02 counter')
            send('ton','INSTALLED')
            send('tquery','PAIRED ANSI',True)
        elif limits:
            send('legacy','DIRECT ABI OPEN')
            send('rsx load badcap','RSX rejected')
            send('rsx load badmon','RSX rejected')
            send('guard','GUARD PASS')
            send('tquery','ABSENT')
            send('ton','INSTALLED')
            send('rsx load seven','RSX updated')
            send('last','01 counter')
            send('rsx load eight','RSX rejected')
            send('last','02 counter')
            send('tquery','PAIRED ANSI',True)
            send('tvt','INSTALLED')
            send('tundo','DECLINED')
            send('tquery','PAIRED VT52',True)
            send('last','03 counter')
            send('guard','GUARD PASS')
        else:
            send('rsx load counter','RSX updated')
            send('ticktest','01 counter')
            send('map','ASM SDK PASS')
            send('big','64512 through FCFFh')
            send('over','FILE WILL NOT FIT')
            send('ticktest','02 counter')
            send('rsx unload tick','RSX updated')
            send('ticktest','Service unavailable')
            send('tquery','PAIRED ANSI',True)
            send('tbad','DECLINED')
            send('tquery','PAIRED ANSI',True)
            for _ in range(3):
                send('tvt','INSTALLED')
                send('tquery','PAIRED VT52',True)
                send('tundo','DECLINED')
                send('tquery','PAIRED VT52',True)
                send('ton','INSTALLED')
                send('tquery','PAIRED ANSI',True)
        send('monitor basic','Basic console')
        send('tquery','ABSENT')
        send('mmsfree',free)
        send('monitor','Basic console')
        print('PASS',case,mode)
    finally:
        t.close()
        (images/(case+('-'+mode if limits else '')+'.log')).write_bytes(t.data)
with tempfile.TemporaryDirectory() as tmp:run(Path(tmp))
