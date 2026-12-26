"""Exercise the SDK and interactive demo using private media copies."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from test_romwbw_system import Terminal
from romwbw_media import DISKDEFS, SIZE
from check_banked_calls import assemble

def program(work, name, path):
    src = path.read_text()
    for label, inc in [('tcap2.inc',ROOT/'src/utilities/common/tcap2.inc'),
                       ('regions.inc',ROOT/'sdk/banked/tcap/regions.inc')]:
        src = src.replace('        INCLUDE '+label,inc.read_text())
    return assemble(work,'z80asm',name,src,256)[0]

def run(w,lab,images,target,out):
    rc = target.startswith('r')
    low = target.endswith('62')
    (w/'disks/images').mkdir(parents=True)
    disk = w/('session.ide' if rc else 'disks/drivea.dsk')
    raw = (images/('Banked-USB.ide' if rc else 'disks/drivea.dsk')).read_bytes()
    start = 1024 if rc else 0
    volume = raw[start:start+SIZE]
    (w/'boot.img').write_bytes(volume)
    (w/'diskdefs').write_text(DISKDEFS)
    for name, path in [('tdemo',ROOT/'sdk/banked/tcap/demo.mac'),
                       ('regtest',ROOT/'tools/tcap/region-test.mac')]:
        data = program(w,name,path)
        print(name,len(data),flush=True)
        if name=='tdemo' and target!='cp62':
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',
                            '0:tdemo.com','shipped.com'],cwd=w,check=True)
            assert (w/'shipped.com').read_bytes()==data + bytes([26])*(-len(data)%128)
            continue
        (w/(name+'.com')).write_bytes(data)
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',
                        name+'.com','0:'+name+'.com'],cwd=w,check=True)
    packed = (w/'boot.img').read_bytes()
    assert packed[:131072]==volume[:131072]
    disk.write_bytes(raw[:start]+packed+raw[start+SIZE:])
    cmd = [str(lab/'rc2014-usb'),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',disk.name] if rc else [str(lab/'cpmsim')]
    t = Terminal(cmd[0],w,command=cmd)
    prompt = r'ROOT\]>  (?: |\r)?A0 \[ROOT\]> '
    def wait(marker):
        t.expect(re.escape(marker)+'|REGION FAILED|Terminal unavailable|Monitor request rejected',240)
        assert not t.data[:t.cursor].endswith((b'FAILED',b'unavailable',b'rejected'))
        print(marker,flush=True)
    def send(line,marker):
        t.type_command(line)
        wait(marker)
        t.expect(prompt,120)
    try:
        if rc:
            t.expect('Boot .*Help.*:',60)
            time.sleep(.5)
            os.write(t.master,b'2')
            time.sleep(.3)
            os.write(t.master,b'\r')
            t.expect('Enter = auto')
            os.write(t.master,b'6' if low else b'\r')
        t.expect(prompt,420)
        send('tdemo','Basic console unchanged.')
        if low:
            send('max62' if rc else 'big','62 KiB COM passed')
            print('PASS',target,flush=True)
            return
        if rc:
            send('assign m:=md0:','M:=MD0:0')
            send('assign m:=','M:=')
            send('mmsinit','MMS active')
        free = 'Free bytes %08Xh' % (244992 if rc else 122240)
        send('mmsfree',free)
        for mode in ['ansi','dec','vt52']:
            send('monitor '+mode,mode.upper()+' console, TCAP 2.0')
            send('regtest','REGION PASS')
            t.type_command('tdemo')
            last = t.cursor
            for action,key,text,position in [
                ('desk',b'','TPA 63K','24;1'),
                ('menu',b't','+'+'-'*24+'+','8;19'),
                ('help',b'\r','+'+'-'*42+'+','17;19'),
                ('back',b'\x1b','+'+'-'*24+'+','8;19'),
                ('restore',b'\x1b','-'*26,'24;1')]:
                if key:
                    os.write(t.master,key)
                if action=='menu':
                    wait('About')  # Skip the identical upper border.
                if mode=='dec' and action!='desk':
                    text='\x1b(0'+('w' if action=='restore' else 'j')
                elif action=='restore':
                    text='+'+'-'*25
                wait(text)
                t.expect(re.escape('\x1b['+position+'H'),120)
                (out/(mode+'-'+action+'.bin')).write_bytes(t.data[last:t.cursor])
                last=t.cursor
            for key,marker in [(b'f','File information'),(b'o',None),
                               (b'v','Popup layers: 2'),(b'\r',None),
                               (b'h','Keyboard help'),(b'\x1b',None),
                               (b't','About'),(b's','System information'),
                               (b'd','Popup layers: 2')]:
                os.write(t.master,key)
                if marker:
                    wait(marker)
                else:
                    t.expect(re.escape('\x1b[24;1H'),120)
            os.write(t.master,b'q')
            t.expect(prompt,120)
        send('big','64512 through FCFFh')
        send('monitor basic','Basic console')
        send('mmsfree',free)
        print('PASS',target,flush=True)
    finally:
        t.close()
        (out/'console.log').write_bytes(t.data)

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=5 or sys.argv[3] not in ('cp','r','cp62','r62'):
        raise SystemExit('screens.py LAB MEDIA cp|r|cp62|r62 NEW_OUTPUT')
    dest=Path(sys.argv[4]).resolve()
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp),Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],dest)
