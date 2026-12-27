from pathlib import Path
import os, sys, re, subprocess, time, tempfile
if not __debug__:
    raise SystemExit('Run with assertions enabled')
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'sdk/banked')]
from banked_mms import module
from check_banked_calls import assemble
from romwbw_media import DISKDEFS,SIZE
from test_romwbw_system import Terminal
from leaf import group, package
lab,images=map(lambda s:Path(s).resolve(),sys.argv[1:3])
case=sys.argv[3]
mode=sys.argv[4]
assert mode in ('full','shells','fallback')
rc=case=='r'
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
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img','0:monitor.com','read.com'],cwd=w,check=True)
    monitor=(w/'read.com').read_bytes()
    assert len(monitor)==0x2400
    if mode=='fallback' and not rc:
        # The linear fallback is its own disk. Test the high utility as a transient.
        low=Path(sys.argv[5]).read_bytes()
        assert len(low)==len(vol)
        (w/'boot.img').write_bytes(low)
        vol=low
        add('checkmon.com',monitor)
    else:
        add('badmon.com',monitor[:-1]+bytes([monitor[-1]^1]))
    if mode=='shells':
        text=(root/'tools/shell13/nest.mac').read_text()
        text=text.replace('        INCLUDE shell.inc',(root/'sdk/banked/shell/shell.inc').read_text())
        add('nest.com',asm('nest',text))
    add('tquery.com',asm('query',(here/'probe.mac').read_text().replace('        INCLUDE tcap2.inc',(root/'src/utilities/common/tcap2.inc').read_text())))
    sdk=root/'sdk/banked'
    source=(sdk/'mms/map.mac').read_text()
    for file in ['mms.inc','calls.inc']:
        source=source.replace('        INCLUDE '+file,(sdk/'mms'/file).read_text())
    add('map.com',asm('map',source))
    if mode=='full':
        code=asm('leaf',(sdk/'counter.mac').read_text().replace('HL,52','HL,436'),0)
        modules=[bytes(package('PLUGIN'+i,'ZZZ'+i,code,1,large=True)) for i in 'ABCDEFGH']
        add('seven.rsx',group(modules[:7]))
        add('badcap.rsx',package('BADCAP','TCAP',code,1,major=2,large=True))
        add('badmon.rsx',package('BADMON','MCON',code,1,large=True))
        add('guard.com',asm('guard',f'PLATFORM EQU {32 if rc else 2}\n'+(here/'guard.mac').read_text().replace('        INCLUDE tcap2.inc',(root/'src/utilities/common/tcap2.inc').read_text())))
        add('eight.rsx',modules[7])
        add('last.com',asm('last',(sdk/'client.mac').read_text().replace("'TICK'","'ZZZG'")))

    for i,name in enumerate(('claim','release','describe')):
        add(name+'.com',asm(name,f'MODE EQU {i}\n'+(here/'owner.mac').read_text()))
    print(case,len(fixed),flush=True)
    packed=(w/'boot.img').read_bytes()
    assert packed[:131072]==vol[:131072]
    disk.write_bytes(raw[:off]+packed+raw[off+SIZE:])
    cmd=[str(lab/'rc2014-usb'),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',disk.name] if rc else [str(lab/'cpmsim')]
    t=Terminal(cmd[0],w,command=cmd)
    prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
    def send(line,mark='',active=False):
        start=len(t.data)
        t.type_command(line)
        t.expect(re.escape(mark)+'|FAILED|Monitor request rejected|ABSENT|RSX rejected|Requires matching',240)
        t.expect(r'ROOT\]>  (?: |\r)?A0 \[ROOT\]> ',25)
        b=bytes(t.data[start:])
        clean=re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]',b'',b)
        print(line,mark,flush=True)
        assert mark.encode() in clean
        if line=='nest':
            pos=0
            for expected in (b'Push 1',b'Push 2',b'Push 3',b'64512 through FCFFh',b'Pop 3',b'Pop 2',b'Pop 1'):
                pos=clean.index(expected,pos)+len(expected)
        if line=='rsx list':
            for service in (b'TCAP 2.0',b'MCON 1.0',b'NDR  ',*[('ZZZ'+i+' 1.0').encode() for i in 'ABCDEFG']):
                assert service in clean, (service, clean[-600:])
        if line=='stat mem':
            assert free.encode() in clean
        if line=='config /show':
            assert ('Free bytes %d' % (244992 if rc else 122240)).encode() in clean
        if line=='tquery' and active:
            plain=b.replace(b'\x1b[0m',b'')
            assert b'\x1b[6;11HX\x1b[6;12HY\x1b[6;13H' in plain and b'\x1b[8;14HW' in plain
            if 'ANSI' in mark:
                assert b'\x1b[0;7mZ' in b
    try:
        if rc:
            t.expect('Boot .*Help.*:',30)
            time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
            t.expect('Enter = auto');os.write(t.master,b'6' if mode=='fallback' else b'\r')
        t.expect(prompt,420)
        if mode=='fallback':
            cmd='monitor' if rc else 'checkmon'
            send(cmd+' ansi','Requires matching 63K TCAP profile')
            send(cmd+' vt52','Requires matching 63K TCAP profile')
            send('monitor','Basic console')
            send('max62' if rc else 'big','62 KiB COM passed')
            send('over62' if rc else 'over','FILE WILL NOT FIT')
            print('PASS',case,mode)
            return
        if rc:
            send('mmsinit','Storage unverified')
            send('assign m:=md0:','M:=MD0:0')
            send('mmsinit','MD0 assigned')
            send('assign m:=','M:=')
            send('mmsinit','MMS active')
        free='239.25 KiB' if rc else '119.375 KiB'
        send('stat mem',free)
        send('tquery','ABSENT')
        send('monitor xyz','MONITOR [BASIC|ANSI|DEC|VT52]')
        send('monitor ansi','ANSI console, TCAP 2.0')
        send('monitor','ANSI console, TCAP 2.0')
        send('tquery','PAIRED ANSI',True)
        send('badmon dec','Monitor request rejected')
        send('tquery','PAIRED ANSI',True)
        if mode=='shells':
            send('rsx load shell','RSX updated')
            send('nest','Pop 1')
        else:
            send('rsx load badcap','RSX rejected')
            send('rsx load badmon','RSX rejected')
            send('rsx load seven','RSX updated')
            send('describe','TEN SERVICES')
            send('rsx list','ZZZG 1.0')
            send('last','01 counter')
            send('rsx load eight','RSX rejected')
            send('big','64512 through FCFFh')
        send('over','FILE WILL NOT FIT')
        send('map','ASM SDK PASS')
        send('stat mem','Maximum loadable COM: 64512 bytes')
        send('config /show','Managed bytes')
        send('claim','FOREIGN SET')
        send('tquery','ABSENT')
        send('monitor vt52','Monitor request rejected')
        send('release','FOREIGN PRESERVED')
        send('monitor vt52','VT52 console, TCAP 2.0')
        send('monitor','VT52 console, TCAP 2.0')
        send('tquery','PAIRED VT52',True)
        if mode=='shells':
            send('nest','Pop 1')
            send('rsx unload shll','RSX updated')
        else:
            send('last','02 counter')
            send('guard','GUARD PASS')
        send('monitor ansi','ANSI console, TCAP 2.0')
        send('tquery','PAIRED ANSI',True)
        send('monitor basic','Basic console')
        send('tquery','ABSENT')
        send('stat mem',free)
        send('monitor','Basic console')
        print('PASS',case,mode)
    finally:
        t.close()
        (images/(case+'-'+mode+'.log')).write_bytes(t.data)
with tempfile.TemporaryDirectory() as tmp:run(Path(tmp))
