"""Only disposable emulator IDE and MD0 images; no permanent storage changes."""
from pathlib import Path
from test_romwbw_system import Terminal
from concurrent.futures import ThreadPoolExecutor
import os,sys,re,shutil,time
sim,rom,results=map(lambda p:Path(p).resolve(),sys.argv[1:4])
prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
def test(tag):
    mode=tag if tag!='62' else '0'
    case='rc-'+tag
    w=results/('native-'+case);w.mkdir(exist_ok=True)
    shutil.copyfile(results/('rc-'+mode+'.ide'),w/'test.ide')
    t=Terminal(sim,w,command=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide'])
    passed=[]
    try:
        t.expect('Boot .*Help.*:',60);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
        t.expect('Enter = auto',60);os.write(t.master,b'6' if tag=='62' else b'\r')
        t.expect('Enter: boot',60);os.write(t.master,b'\r')
        t.expect(prompt,100)
        n=int(tag) if tag.isdigit() and tag!='62' else 0
        free=(n*32768 if n<4 else 253952)-8960
        def send(line,expected=None):
            t.type_command(line)
            if expected:t.expect(expected,90)
            t.expect(prompt,60)
            passed.append(line)
            print(case,line,'PASS',flush=True)
        send('ver /v','TPA available: '+('62K' if tag=='62' else '63K'))
        send('mmsfree','MMS unavailable')
        send('stat mem','MMS unavailable' if tag=='0' or n else None)
        send('config /show')
        send('max62' if tag=='62' else 'big','62 KiB COM passed' if tag=='62' else 'PASS 64512')
        send('rsx list');send('cpx list')
        if n:
            send('assign m:=md0:', 'M:=MD0:0')
            send('assign m:=','M:=')
            send('mmsinit','MMS active')
            send('mmsfree',f'Free bytes {free:08X}h')
            send('stat mem detail','MAXALLOC')
            for line,marker in [('blocks','QC PASS'),('limits','QC PASS'),('high','PHASE PASS'),('lifetime','Lifetime armed'),('lifetime','Lifetime passed'),('leak',None),('mmsfree',f'Free bytes {free:08X}h'),('abandon',None),('mmsfree',f'Free bytes {free:08X}h'),('sweep','Sweep passed'),('mmsfree',f'Free bytes {free:08X}h')]:
                send(line,marker)
            t.type_command('cold');t.expect('MD0 recovered',60);t.expect(prompt,100)
            send('mmsfree','MMS unavailable')
            send('assign m:=md0:','M:=MD0:0')
            send('dir m:','NO FILE')
        print(case,'CASE PASS',flush=True)
        return True
    except Exception as e:
        print(case,'CASE FAIL',str(e)[-1400:],flush=True)
        return False
    finally:t.close();(w/'passed.txt').write_text('\n'.join(passed)+'\n')
with ThreadPoolExecutor(max_workers=4) as pool:passed=list(pool.map(test,sys.argv[4:]))
sys.exit(not all(passed))
