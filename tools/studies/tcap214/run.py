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
rc=case.endswith('r')
a=case.startswith('a')
def run(w):
    (w/'disks/images').mkdir(parents=True)
    disk=w/('session.ide' if rc else 'disks/drivea.dsk')
    raw=(images/('sys' if a else 'base')/('Banked-USB.ide' if rc else 'disks/drivea.dsk')).read_bytes()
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
    code=asm('body','        ASEG\n        ORG 0\nWORK EQU 436\n'+(here/'body.inc').read_text()+'        END\n',0)
    add('term.rsx',package('TERM','TPRV',code,1,large=True))
    stub='''DO:     LD D,84
        LD BC,0DF0H
        JP 5'''
    s=(here/'client.mac').read_text()
    if a:
        for n,e in [('enable',2),('disable',3)]:
            add(n+'.com',asm(n,'        ASEG\n        ORG 100H\n        LD E,'+str(e)+'\n        CALL DO\n        JP 0\n'+stub+'\n        END\n'))
    else:
        stub='DO:     JP 0'
        s=s.replace('; lookup','''        LD C,182
        LD DE,REQ
        CALL 5
        OR A
        JP NZ,MISS
        LD (DO+1),HL''')
    client=asm('client',s.replace('; dispatch',stub))
    add('tcheck.com',client)
    print(case,'fixed',len(fixed),'body',len(code),'client',len(client),flush=True)
    packed=(w/'boot.img').read_bytes()
    assert packed[:131072]==vol[:131072]
    disk.write_bytes(raw[:off]+packed+raw[off+SIZE:])
    cmd=[str(lab/'rc2014-usb'),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',disk.name] if rc else [str(lab/'cpmsim')]
    t=Terminal(cmd[0],w,command=cmd)
    prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
    def send(line,mark='',bench=False):
        start=len(t.data)
        t.type_command(line)
        if bench:
            t.expect('QSTART|QABSENT|QFAIL')
            at=time.monotonic()
            t.expect('QDONE..|QFAIL',40)
            print(round(1000*(time.monotonic()-at),2),'ms',flush=True)
        t.expect(prompt,120)
        b=bytes(t.data[start:]).replace(b'\r',b'').split(b'\n',1)[-1]
        print(line,repr(b[:105]),flush=True)
        assert mark.encode() in b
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
        send('tcheck','QABSENT')
        for i in range(2):
            send('enable' if a else 'rsx load term')
            send('tcheck','\x1b[H\x1b[HQSTARTQDONE',True)
            send('big','64512 through FCFFh')
            send('tcheck','QDONE',True)
            send('disable' if a else 'rsx unload tprv')
            send('tcheck','QABSENT')
        send('mmsfree',free)
        send('monitor','Basic console')
        print('PASS',case)
    finally:
        t.close()
        (images/(case+'.log')).write_bytes(t.data)
with tempfile.TemporaryDirectory() as tmp:run(Path(tmp))
