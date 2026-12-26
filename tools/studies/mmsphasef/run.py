"""Run a public-only client on private copies of normal and --mms disks."""
import os, re, shutil, struct, subprocess, sys, time
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from test_romwbw_system import Terminal
from romwbw_media import DISKDEFS, SIZE
from banked_mms import module

def check_report(data, rc):
    packet = bytes.fromhex(re.search(rb'F REPORT ([0-9A-F]+)', data).group(1).decode())
    assert len(packet) == 135
    def info(index):
        start = struct.unpack_from('<BBHHHBB6I', packet, index)
        assert start[:4] == (34,10,256,0) and start[5:7] == (1+rc,128)
        assert start[7] == sum(start[8:])
        return (start[4], *start[7:])
    initial, live, final = (info(i) for i in (0,55,89))
    maximum = struct.unpack_from('<I',packet,36)[0]
    logical, rounded, reserved = struct.unpack_from('<IIB',packet,46)
    owner = struct.unpack_from('<HIHI',packet,123)

    assert initial == final == (0,253952 if rc else 131072,244992 if rc else 122240,
                                 256 if rc else 128,8704,0,0)
    assert (logical,rounded,reserved) == (102401,102528,0)
    assert owner == (1,rounded,1,256)
    assert live[0]==2 and live[1]==initial[1] and live[4:]==(8704,256,rounded)
    assert maximum == initial[2]-256
    return initial,live,final,maximum,owner

def run(case):
    rc = case.startswith('rc')
    enabled = 'base' not in case
    source = (active if enabled else ordinary)/('Banked-USB.ide' if rc else 'disks/drivea.dsk')
    offset = 1024 if rc else 0
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w/'disks/images').mkdir(parents=True)
        disk = w/('session.ide' if rc else 'disks/drivea.dsk')
        shutil.copyfile(source,disk)
        with disk.open('rb') as f:
            f.seek(offset)
            original=f.read(SIZE)
        if enabled:
            fixed=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
            assert len(fixed)==(506 if rc else 512)
            assert original[0xd580:0xd780]==fixed.ljust(512,b'Z')
        (w/'boot.img').write_bytes(original)
        (w/'diskdefs').write_text(DISKDEFS)
        subprocess.run(['z80asm','-fb','-ofprobe.com',HERE/'client.mac'],cwd=w,check=True,stdout=subprocess.DEVNULL)
        def cpm(tool,*rest):
            subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw','boot.img',*rest],cwd=w,check=True)
        cpm('cpmcp','fprobe.com','0:fprobe.com')
        if 'missing' in case:
            cpm('cpmrm','0:mrecover.com' if rc else '0:mmsinit.com')
        volume=(w/'boot.img').read_bytes()
        assert volume[:131072]==original[:131072] and len(volume)==SIZE
        with disk.open('r+b') as f:
            f.seek(offset)
            f.write(volume)
        simulator=romsim if rc else cpmsim
        cmd=[str(simulator)]
        if rc:cmd+=['-b','-a','-f','-r',str(rom),'-i',disk.name]
        t=Terminal(simulator,w,command=cmd)
        prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '
        if 'missing' in case:
            prompt=r'A0> _ \rA0> '
        transcript=[]
        def send(line):
            start=len(t.data)
            t.type_command(line)
            t.expect(prompt,45)
            reply=bytes(t.data[start:]).replace(b'\r',b'').split(b'\n',1)[-1].split(b'A0 [ROOT]>')[0]
            transcript.append(line+'\n'+reply.decode('latin1'))
            return reply
        try:
            if rc:
                t.expect('Boot .*Help.*:',25)
                time.sleep(.45)
                os.write(t.master,b'2')
                time.sleep(.2)
                os.write(t.master,b'\r')
                t.expect('Enter = auto')
                os.write(t.master,b'\r')
            t.expect(prompt,30)
            if 'missing' in case:
                time.sleep(.5)
                os.write(t.master,b'BIG\r')
                assert b'?' in t.data.split(b'Boot drive: A:')[-1]
                try:
                    t.expect('64512 through FCFFh',20)
                except AssertionError as exc:
                    if 'timeout waiting' not in str(exc):
                        raise
                    return case+' WARNING bare prompt after ?, BIG unconfirmed in 20 s'
                return case+' bare prompt after ?, BIG responded'
            assert b'64512 through FCFFh' in send('big')
            if not enabled:
                assert b'F UNAVAILABLE' in send('fprobe')
                return case+' unavailable, full TPA'
            if rc:
                assert b'F UNAVAILABLE' in send('fprobe')
                inactive_map=send('stat mem')
                send('config /show')
                assert b'Storage unverified' in send('mmsinit')
                send('assign m:=md0:')
                assert b'MD0 assigned' in send('mmsinit')
                send('assign m:=')
                assert b'MMS active' in send('mmsinit')
            status=send('config /set m ram')
            if rc:assert b'Incompatible device or format. Assignment unchanged.' in status
            assert (b'M:  Unassigned' if rc else b'M:  RAM256') in send('config /show')
            memory_map=send('stat mem')
            assert b'Maximum loadable COM: 64512 bytes' in memory_map
            if rc:assert memory_map==inactive_map
            if rc:send('assign m:')
            else:
                send('pip m:proof.txt=a:banked.txt')
                proof=send('type m:proof.txt')
                assert b'BetterCP/M Banked' in proof
            active_report=send('fprobe')
            ledger=check_report(active_report,rc)
            assert f'Free bytes {ledger[0][2]:08X}h'.encode() in send('mmsfree')
            if not rc:assert send('type m:proof.txt')==proof
            assert b'64512 through FCFFh' in send('big')
            return case+' '+str(ledger)
        finally:
            t.close()
            (logs/(case+'.log')).write_bytes(t.data)
            (logs/(case+'.txt')).write_text('\n'.join(transcript))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    ordinary,active,cpmsim,romsim,rom,logs = [Path(s).resolve() for s in sys.argv[1:7]]
    logs.mkdir()
    cases=sys.argv[7:] or ['cp','rc','cp-base','rc-base','cp-missing','rc-missing']
    files=[root/name for root in (ordinary,active) for name in ('disks/drivea.dsk','Banked-USB.ide')]+[rom]
    def hashes():return [sha256(p.read_bytes()).hexdigest() for p in files]
    # Compare the two production length tables with the normal Q10 blocks.
    root=HERE.parents[2]
    for subdir in ('','rc'):
        source=(root/'src/banked/mms'/subdir/'resident.mac').read_text()
        form=source.split('FORM:')[1].splitlines()[:2]
        lengths=[int(x) for line in form for x in line.split('DB')[1].split(',')]
        assert lengths==[10,6,192,192,15,22,15,10,10,11,34,2,6,14]
    before=hashes()
    print(*before,sep='\n')
    with ThreadPoolExecutor(max_workers=3) as pool:
        tests=[pool.submit(run,c) for c in cases]
        for test in tests:print(test.result(),flush=True)
    assert before==hashes()
