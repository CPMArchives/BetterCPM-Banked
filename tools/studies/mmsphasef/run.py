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
        # Use the production STAT formatter during a live allocation. Exiting
        # to the CCP before invoking STAT would retire the foreground owner.
        src=HERE.parents[2]/'src/banked/mms'
        lib=HERE.parents[2]/'sdk/banked/mms'
        display=(lib/'mms.inc').read_text()+(lib/'calls.inc').read_text()
        display+=(src/'report.inc').read_text().replace('; @detail@',(src/'detail.inc').read_text())
        (w/'display.inc').write_text(display)
        shutil.copyfile(HERE/'client.mac',w/'client.mac')
        subprocess.run(['z80asm','-fb','-ofprobe.com','client.mac'],cwd=w,check=True,stdout=subprocess.DEVNULL)
        def cpm(tool,*rest):
            subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw','boot.img',*rest],cwd=w,check=True)
        cpm('cpmcp','fprobe.com','0:fprobe.com')
        if enabled:
            assert b'\0MMSFREE COM' not in original[131072:147456]
            (w/'mmsfree.com').write_bytes(module(w,'free',256)[0])
            cpm('cpmcp','mmsfree.com','0:mmsfree.com')
        if sdk:
            for name in ('example.com','sdkcheck.com','map.com'):
                cpm('cpmcp',sdk/name,'0:'+name)
        damaged=case.endswith(('-missing','-truncated','-mismatch','-corrupt','-empty','-oversize'))
        if damaged:
            name='mrecover.com' if rc else 'mmsinit.com'
            cpm('cpmcp','0:'+name,'saved.com')
            cpm('cpmrm','0:'+name)
            if not case.endswith('-missing'):
                data=bytearray((w/'saved.com').read_bytes())
                if case.endswith('-empty'):
                    data=bytes()
                elif case.endswith('-oversize'):
                    data=bytes(8192-len(data))+data
                elif case.endswith('-truncated'):
                    del data[-128:]
                elif case.endswith('-mismatch'):
                    cpm('cpmcp','0:mmsfree.com','wrong.com')
                    data=(w/'wrong.com').read_bytes()
                else:
                    data[64]^=1
                (w/'bad.com').write_bytes(data)
                cpm('cpmcp','bad.com','0:'+name)
        volume=(w/'boot.img').read_bytes()
        assert volume[:131072]==original[:131072] and len(volume)==SIZE
        with disk.open('r+b') as f:
            f.seek(offset)
            f.write(volume)
        simulator=romsim if rc else cpmsim
        cmd=[str(simulator)]
        if rc:cmd+=['-b','-a','-f','-r',str(rom),'-i',disk.name]
        t=Terminal(simulator,w,command=cmd)
        prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
        transcript=[]
        def send(line):
            start=len(t.data)
            t.type_command(line)
            t.expect(prompt,180 if rc else 45)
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
            t.expect(prompt,180 if rc else 30)
            diagnostic=b'.COM missing or invalid. MMS unavailable.'
            assert t.data.count(diagnostic)==int(damaged)
            if damaged:
                assert name.upper().encode() + diagnostic[4:] in t.data
                assert b'F UNAVAILABLE' in send('fprobe')
                if sdk:
                    assert b'No MMS' in send('example')
                    assert b'No MMS' in send('map')
                assert b'64512 through FCFFh' in send('big')
                assert t.data.count(diagnostic)==1
                return case+' refused, startup restored, BIG passed'
            assert b'64512 through FCFFh' in send('big')
            if not enabled:
                assert b'F UNAVAILABLE' in send('fprobe')
                if sdk:
                    assert b'No MMS' in send('example')
                    assert b'No MMS' in send('map')
                return case+' unavailable, full TPA'
            if rc:
                assert b'F UNAVAILABLE' in send('fprobe')
                if sdk:
                    assert b'No MMS' in send('example')
                    assert b'No MMS' in send('map')
                inactive_map=send('stat mem')
                assert b'MMS unavailable' in send('config /show')
                assert b'MMS unavailable' in inactive_map
                assert b'Storage unverified' in send('mmsinit')
                send('assign m:=md0:')
                assert b'MD0 assigned' in send('mmsinit')
                send('assign m:=')
                assert b'MMS active' in send('mmsinit')
            status=send('config /set m ram')
            if rc:assert b'MD0 in use by MMS. Assignment unchanged.' in status
            drives=send('config /show')
            assert (b'M:  Unassigned' if rc else b'M:  RAM256') in drives
            summary=b'Managed bytes 253952   Free bytes 244992' if rc else b'Managed bytes 131072   Free bytes 122240'
            assert summary in drives
            memory_map=send('stat mem')
            assert b'Maximum loadable COM: 64512 bytes' in memory_map
            banks = b'16 x 32 KiB = 512 KiB total' if rc else b'16 x 36 KiB = 576 KiB banked + 28 KiB shared = 604 KiB total'
            managed = b'248 KiB (253,952 bytes)' if rc else b'128 KiB (131,072 bytes)'
            free = b'239.25 KiB (244,992 bytes)' if rc else b'119.375 KiB (122,240 bytes)'
            assert banks in memory_map and b'Managed   '+managed in memory_map
            assert b'Free      '+free in memory_map and b'MAXALLOC' not in memory_map
            assert (b'Metadata 256' if rc else b'Metadata 128') in memory_map
            assert b'Pinned 8704   Reserved 0   Payload 0' in memory_map
            details=send('stat mem detail')
            assert (b'MAXALLOC  239 KiB (244,736 bytes)' if rc else b'MAXALLOC  119.125 KiB (121,984 bytes)') in details
            assert b'Reservations    Reserved bytes' in details
            # Continue each page, then separately quit at the first pause.
            more='-- More --  Space continues, Q quits'
            start=len(t.data)
            t.type_command('stat mem detail /pause')
            pages=0
            while t.expect(more+'|'+prompt,180 if rc else 45)==more:
                pages+=1
                assert pages<=8
                os.write(t.master,b' ')
            assert pages and b'Reservations    Reserved bytes' in t.data[start:]
            t.type_command('stat mem detail /pause')
            t.expect(more,180 if rc else 45)
            os.write(t.master,b'q')
            t.expect(prompt,30)
            if rc:send('assign m:')
            else:
                send('pip m:proof.txt=a:banked.txt')
                proof=send('type m:proof.txt')
                assert b'BetterCP/M Banked' in proof
            if sdk:
                assert (b'C free 244992' if rc else b'C free 122240') in send('example')
                assert b'C SDK PASS' in send('sdkcheck')
                assert b'ASM SDK PASS' in send('map')
            active_report=send('fprobe')
            ledger=check_report(active_report,rc)
            assert b'Reserved 256   Payload 102528' in active_report
            assert (b'Free      138.625 KiB (141,952 bytes)' if rc else b'Free      18.75 KiB (19,200 bytes)') in active_report
            assert re.search(rb'(?m)^[1-9][0-9]* +1 +102528 +1 +256$',active_report)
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
    sdk=Path(os.environ['MMS_SDK']).resolve() if 'MMS_SDK' in os.environ else None
    logs.mkdir()
    cases=sys.argv[7:] or [p+s for s in ('','-base','-missing','-truncated','-mismatch','-corrupt','-empty','-oversize') for p in ('cp','rc')]
    files=[root/name for root in (ordinary,active) for name in ('disks/drivea.dsk','Banked-USB.ide')]+[rom]
    def hashes():return [sha256(p.read_bytes()).hexdigest() for p in files]
    # Compare the two production length tables with the normal Q10 blocks.
    root=HERE.parents[2]
    for subdir in ('','rc'):
        source=(root/'src/banked/mms'/subdir/'resident.mac').read_text()
        form=source.split('FORM:')[1].splitlines()[:2]
        lengths=[int(x) for line in form for x in line.split('DB')[1].split(',')]
        assert lengths==[10,6,192,192,15,22,15,10,10,11,34,2,6,14]
    if sdk:
        files.extend(sdk/name for name in ('example.com','sdkcheck.com','map.com'))
    before=hashes()
    print(*before,sep='\n')
    with ThreadPoolExecutor(max_workers=3) as pool:
        tests=[pool.submit(run,c) for c in cases]
        for test in tests:print(test.result(),flush=True)
    assert before==hashes()
