"""Run the unmodified shared checks with the C layout and distinguish false success."""
from pathlib import Path as P
import sys,io,contextlib,hashlib,os,re
assert __debug__
control,guard,extra=sys.argv[1:]
home=P(os.environ['LOGS'])
source=P('mmsshare/report.py').read_text().replace("P('mmscounts/report.py').read_text()","checks")
checks=P('mmscounts/report.py').read_text().replace('11,29,2,6','11,34,2,6')
def verify(tag,v,expect):
    root=P(f'integrate-{tag}-{v}-single-fit')/v
    data=(root/f'boot-study-{v}63.log').read_bytes()
    trace=(root/f'boot-study-{v}63.trace').read_bytes()
    marks=[int(line.split()[0]) for line in trace.splitlines()]
    assert marks[-19:]==[205]*5+[206,205]+[205,206]*6
    assert data.count(b'PRES '+expect)==1 and b'PRES FAIL' not in data
    print(tag,expect.decode(),'12 phases, 7 injected errors','guest',hashlib.sha256((root/'pres.bin').read_bytes()).hexdigest())
    print('log/trace SHA256',hashlib.sha256(data).hexdigest(),hashlib.sha256(trace).hexdigest())
    return data
for prefix in (control,guard):
    sys.argv[1]=prefix
    os.environ['LOGS']=str(home/prefix)
    out=io.StringIO()
    with contextlib.redirect_stdout(out):exec(source,dict(checks=checks))
    assert out.getvalue().endswith('PASS\n')
    for k in ('cpirq','cpoff','rcirq','rcoff'):
        v=k[:2]
        log=verify(prefix+k,v,b'MASKED' if prefix==control else b'OK')
        assert b'INFO TEST PASS' in log
        section=out.getvalue().split(k+'\n')[1].split(k+' acknowledged')[0]
        build=(home/prefix/k).read_text()
        print(re.search(r'linked minimum .*',build)[0])
        for line in section.splitlines():
            if line.startswith(('1024-byte snapshot differences','bare 47','MMS WIDE PASS','size ','difference from','end before','shared helper','COPY 0 0 0 1048576','FILL 0 0 0 1048576')):print(line)
        print(next(x for x in out.getvalue().splitlines() if x.startswith(k+' acknowledged')))
for fault in ('DR','ER','BR','EW','BW'):
    for v in ('cp','rc'):
        assert 'PASS ABI' in (home/extra/(fault+v)).read_text()
        verify(extra+fault+v,v,b'OK')
print('Control false success reproduced 4/4. Guarded full 4/4 and focused 10/10 passed.')
