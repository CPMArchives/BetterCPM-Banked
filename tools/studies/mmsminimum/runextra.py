"""Additional independent extension admission, capacity and unmodified SDK checks."""
from pathlib import Path
from test_romwbw_system import Terminal
from concurrent.futures import ThreadPoolExecutor
import os,sys,shutil,time
results,cp,rc,rom=map(lambda p:Path(p).resolve(),sys.argv[1:5])
mode=sys.argv[5]
assert mode in ('extensions','shells','combined')
p=r'ROOT\]>  \rA0 \[ROOT\]> '
def test(case):
    isrc=case.startswith('rc-')
    active=case in ('case-1','case-2','case-3','case-4','rc-1','rc-2','rc-3','rc-8')
    w=results/(mode+'-native-'+case); w.mkdir(exist_ok=True)
    if isrc:
        shutil.copyfile(results/('extra-'+case+'.ide'),w/'test.ide')
        t=Terminal(rc,w,command=[str(rc),'-b','-a','-f','-r',str(rom),'-i','test.ide'])
    else:
        (w/'disks/images').mkdir(parents=True,exist_ok=True)
        shutil.copyfile(results/('extra-'+case+'.dsk'),w/'disks/drivea.dsk')
        t=Terminal(cp,w,command=[str(cp)])
    try:
        if isrc:
            t.expect('Boot .*Help.*:',60);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
            t.expect('Enter = auto',60);os.write(t.master,b'\r')
        t.expect('Enter: boot',60);os.write(t.master,b'\r');t.expect(p,60)
        def send(cmd,marker):
            t.type_command(cmd);t.expect(marker,30);t.expect(p,60);print(case,cmd,'PASS',flush=True)
        if isrc and active:
            send('assign m:=md0:','M:=MD0:0')
            send('assign m:=','M:=')
            send('mmsinit','MMS active')
        send('fallback','Free bytes' if active else 'Conventional TPA fallback')
        if active:
            send('need64','64 KiB refused: SPACE' if case[-1] in '12' else 'Sweep passed')
        if case!='plain62' and mode in ('shells','combined'):
            send('rsx load shell','RSX updated')
            start=len(t.data)
            send('nest','Pop 1')
            trace=bytes(t.data[start:]);pos=0
            for mark in (b'Push 1',b'Push 2',b'Push 3',b'64512 through FCFFh',b'Pop 3',b'Pop 2',b'Pop 1'):
                pos=trace.index(mark,pos)+len(mark)
            send('rsx unload shll','RSX updated')
        if case!='plain62' and mode in ('extensions','combined'):
            if mode=='extensions':send('sdkmap','ASM SDK PASS' if active else 'ASM SDK FAIL|No MMS')
            send('rsx load seven','RSX updated')
            send('rsx list','ZZZG 1.0')
            send('last','01 counter')
            send('rsx load eight','RSX rejected')
            send('big','PASS 64512')
            if mode=='combined':send('sdkmap','ASM SDK PASS' if active else 'ASM SDK FAIL|No MMS')
            send('last','02 counter')
        print(case,'CASE PASS',flush=True)
        return True
    except Exception as e:
        print(case,'CASE FAIL',str(e)[-900:],flush=True)
        return False
    finally:t.close()
with ThreadPoolExecutor(max_workers=6) as pool:
    passed=list(pool.map(test,sys.argv[6:]))
sys.exit(not all(passed))
