"""Native cpmsim evidence; disposable emulator directories only."""
from pathlib import Path
from test_romwbw_system import Terminal
from concurrent.futures import ThreadPoolExecutor
import os,sys,re,shutil
sim=Path(sys.argv[1]).resolve()
results=Path(sys.argv[2]).resolve()
prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
def test(case):
    w=results/('native-'+case); w.mkdir(exist_ok=True)
    (w/'disks/images').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(results/(case+'.dsk'),w/'disks/drivea.dsk')
    t=Terminal(sim,w,command=[str(sim)])
    passed=[]
    try:
        t.expect('Enter: boot',30)
        os.write(t.master,b'\r')
        t.expect(prompt,30)
        def send(line,expected=None):
            t.type_command(line)
            if expected:t.expect(expected,75)
            t.expect(prompt,45)
            passed.append(line)
            print(case,line,'PASS',flush=True)
        n=int(case[-1]) if case.startswith('case-') else 0
        send('ver /v', 'TPA available: '+('62K' if case=='plain62' else '63K'))
        send('stat mem', 'MMS unavailable' if case=='case-0' else None)
        send('mmsfree', f'Free bytes {n*32768-8832:08X}h' if n else 'MMS unavailable')
        send('big','PASS 64512 through FCFFh' if case!='plain62' else '63488|62 KiB COM passed|PASS 63488')
        send('config /show')
        send('rsx list')
        send('cpx list')
        if n:
            send('stat mem detail','MAXALLOC')
            send('blocks','QC PASS')
            send('limits','QC PASS')
            send('high','PHASE PASS')
            send('lifetime','Lifetime armed')
            send('lifetime','Lifetime passed')
            send('leak')
            send('mmsfree',f'Free bytes {n*32768-8832:08X}h')
            send('abandon')
            send('mmsfree',f'Free bytes {n*32768-8832:08X}h')
            send('sweep','Sweep passed')
            send('mmsfree',f'Free bytes {n*32768-8832:08X}h')
        t.type_command('cold')
        t.expect('Try BIG',60)
        t.expect(prompt,60)
        send('mmsfree',f'Free bytes {n*32768-8832:08X}h' if n else 'MMS unavailable')
        print(case,'CASE PASS',flush=True)
        return True
    except Exception as e:
        print(case,'CASE FAIL',str(e)[-1200:],flush=True)
        return False
    finally:
        t.close()
        (w/'passed.txt').write_text('\n'.join(passed)+'\n')
with ThreadPoolExecutor(max_workers=5) as pool:
    passed=list(pool.map(test,sys.argv[3:]))
sys.exit(not all(passed))
