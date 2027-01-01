"""Run only on disposable copies of the qualified control."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import probe
from check_banked_cpx import DISKDEFS, Terminal, ide_header

if not __debug__:
    raise SystemExit('Assertions required')
src, root, work, *rom = [Path(arg).resolve() for arg in sys.argv[1:]]
rc = bool(rom)
machine = 'romwbw' if rc else 'cpmsim'
profile = os.environ.get('SUBMIT_PROFILE', 'base/'+machine+'-63')
assert profile in ('base/'+machine+'-63', 'base/'+machine+'-62',
                   'plain/'+machine+'-63', 'tc/'+machine+'-63')
source = (root/profile/'drivers.img').read_bytes()
digest = hashlib.sha256(source).hexdigest()
rows = [json.loads(line) for line in (root.parent/'links.jsonl').read_text().splitlines()]
row, = [r for r in rows if r['path']=='maintenance/'+profile+'/drivers.img']
assert row['image']==digest
stock = src.is_file()
if not stock:
    assert profile=='base/cpmsim-63'
probe.prefix = ""
probe.body = (HERE/'observe.inc').read_text().replace(
    'BANKZERO', 'memory[0]').replace('ACC', 'A')
for k, name in [('BEFORE','BEFORE'), ('AFTER','AFTER'), ('STOP','STOPQ'), ('REUSER','REUSER')]:
    probe.body = probe.body.replace(k+'_PC',str(row['symbols'][name]))
work.mkdir(exist_ok=False)
sim = src if stock else probe.build(rc, src, work)
fields = 'reason operation tag expected final user restored deletes prefixes assoc pds dma stopped injected'.split()
cases = dict(tail='N', last='N', direct='N', absent='S', before='B', after='A', failed='F',
             signalled='T', successor='W', repeat='R', close_error='C', delete_error='D', read='I')
if stock:
    cases = {k:v for k,v in cases.items() if v in 'NTW'}


def run(w, case):
    disk = w/'disk'
    disk.write_bytes(source)
    (w/'diskdefs').write_text(DISKDEFS)
    fmt = 'bettercpm-romwbw'
    def put(name, data):
        (w/'file').write_bytes(data)
        subprocess.run(['cpmcp','-T','raw','-f',fmt,'disk','file','0:'+name],cwd=w,check=True)
    put('WBIG.COM', bytes(65536))
    put('WOK.COM', bytes.fromhex('1109010e09cd0500c9')+b'NEXT PROGRAM OK$')
    # Public Make/Write/Close of a successor queue followed by the private
    # cooperating-program failure notice. A real replacement must survive.
    first = b'WBIG'
    if case=='read':
        put('WREAD.COM', b'\xc9'*128)
        first = b'WREAD'
    if cases[case] in 'TW':
        first = b'WSIG'
        code = bytearray()
        if case=='successor':
            for func in (19,22,26,21,16):
                code.extend(bytes([17, 144 if func==26 else 96, 1, 14, func, 205, 5, 0]))
        code.extend(bytes.fromhex('1153420ef5cd0500c9'))
        code = code.ljust(96,b'\0')+b'\x01$$$     SUB'+bytes(24)
        code = code.ljust(144,b'\0')+b'\x09ECHO KEPT'
        put('WSIG.COM', code.ljust(272,b'\0'))
    put('WJOB.SUB', first+b'\r\n'+(b'' if case in ('last','delete_error') else b'ECHO UNREAD\r\n')+b'\x1a')
    cmd = [str(sim)]
    if rc:
        media = w/'session.ide'
        media.write_bytes(ide_header(disk.read_bytes())+disk.read_bytes())
        cmd += ['-b','-8','-c','-R','-f','-r',str(rom[0]),'-i','session.ide']
    else:
        os.environ['CCP_CYCLES'] = str(w/'counter.log')
        (w/'disks/images').mkdir(parents=True)
        media = w/'disks/drivea.dsk'
        media.write_bytes(disk.read_bytes())
    t = Terminal(sim, w, command=cmd)
    try:
        if rc:
            t.expect(r'Boot \[H=Help\]:',180)
            time.sleep(.5)
            os.write(t.master,b'2')
            time.sleep(.3)
            os.write(t.master,b'\r')
        t.expect(r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> ',300 if rc else 180)
        (w/'armed').write_text(cases[case])
        t.type_command('wbig' if case=='direct' else 'submit wjob')
        if cases[case] in 'CD':
            time.sleep(.1)
        elif case=='read':
            t.expect('READ ERROR',60)
        elif case=='successor':
            t.expect('KEPT',60)
        elif case=='signalled':
            t.expect('WSIG',60)
        else:
            t.expect('FILE WILL NOT FIT',60)
        if cases[case] in 'NTWI':
            t.expect(r'\rA0[^\r\n]*> ',30)
            t.type_command('wok')
            t.expect('NEXT PROGRAM OK',30)
            t.expect(r'\rA0[^\r\n]*> ',30)
            assert b'UNREAD' not in t.data
        if stock:
            return dict(case=case, resumed=True, stock=True)
        for _ in range(500):
            if (w/'result').exists() and (w/'result').stat().st_size:
                break
            time.sleep(.02)
        assert (w/'result').exists()
    finally:
        t.close()
    values = list(map(int,(w/'result').read_text().split()))
    assert len(values)==len(fields)
    disk.write_bytes(media.read_bytes()[-len(source):])
    files = subprocess.check_output(['cpmls','-f',fmt,'disk'],cwd=w,text=True).lower().split()
    assert 'wbig.com' in files
    return dict(case=case, resumed=cases[case] in 'NTWI', queue='$$$.sub' in files, **dict(zip(fields,values)))


def execute(case):
    with tempfile.TemporaryDirectory(dir='/tmp') as td:
        return dict(profile=profile, image=digest, **run(Path(td),case))


with ThreadPoolExecutor(max_workers=4 if rc else 1) as pool:
    for record in pool.map(execute,cases):
        print(json.dumps(record),flush=True)
