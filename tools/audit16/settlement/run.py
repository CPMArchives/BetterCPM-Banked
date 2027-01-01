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
from check_banked_calls import assemble
from check_banked_cpx import DISKDEFS, Terminal, ide_header

if not __debug__:
    raise SystemExit('Assertions required')
src, root, work, *rom = [Path(arg).resolve() for arg in sys.argv[1:]]
rc = bool(rom)
machine = 'romwbw' if rc else 'cpmsim'
profile = 'base/'+machine+'-63'
source = (root/profile/'drivers.img').read_bytes()
digest = hashlib.sha256(source).hexdigest()
records = HERE.parents[2]/'docs/engineering/evidence/ccp16-warm'
assert any(r['profile'] == profile and r['image'] == digest
           for r in map(json.loads, (records/(machine+'.jsonl')).read_text().splitlines()))
probe.prefix = ""
probe.body = (HERE/'observe.inc').read_text().replace(
    'BANKZERO', '(ramrom+(50<<14))' if rc else 'memory[0]').replace(
    'ACC', 'cpu_z80.R1.br.A' if rc else 'A')
work.mkdir(exist_ok=False)
sim = probe.build(rc, src, work)
def assemble_trial(repair):
    text = f'REPAIR EQU {repair}\n'+(HERE/'trial.mac').read_text()
    code, labels = assemble(work, 'z80asm', 'trial'+str(repair), text, 0x199f)
    assert len(code) <= 0xb7 and labels['CANCELQ']==0x199f
    assert labels['AFTER']==0x19de and labels['STOPQ']==0x19f1
    return code, labels


variants = [assemble_trial(0), assemble_trial(1)]
fields = 'reason active end_active user end_user deletes result shell_calls prefixes assoc pds dma clean changes latch file_op injected'.split()
cases = ['control','control-last','direct','read','tail','last','tagged-last','user','failed','before','after']


if not rc:
    cases += ['user-failed', 'user-before', 'user-after', 'repair-before', 'repair-after', 'repair-repeat']


def run(w, case):
    disk = w/'disk'
    disk.write_bytes(source)
    (w/'diskdefs').write_text(DISKDEFS)
    fmt = 'bettercpm-romwbw'
    def put(name, data):
        (w/'file').write_bytes(data)
        subprocess.run(['cpmcp','-T','raw','-f',fmt,'disk','file','0:'+name],cwd=w,check=True)
    put('WBIG.COM', bytes(65536))
    put('WREAD.COM', b'\xc9'*128)
    repair = case.startswith('repair-')
    code, symbols = variants[int(repair)]
    kind = b'U' if repair or case.startswith('user') else {'tagged-last':b'L','read':b'R'}.get(case,b'N')
    (w/'kind').write_bytes(kind)
    put('WJOB.SUB', b'WBIG\r\n'+(b'' if case.endswith('last') else b'ECHO UNREAD\r\n')+b'\x1a')
    fixture = bytearray(code.ljust(0xb7, b'\0'))
    fault = case.removeprefix('user-').removeprefix('repair-')
    if fault == 'repeat':
        fault = 'after'
        restore = symbols['REUSER']-0x199f
        fixture[restore:restore+3] = b'\xc3\x0f\x4c'
    if fault in ('before','after','failed'):
        at = symbols['AFTER' if fault=='after' else 'BEFORE']-0x199f
        fixture[at:at+3] = b'\x3e\xff\x00' if fault=='failed' else b'\xc3\x0f\x4c'
    (w/'fixture').write_bytes(bytes([not case.startswith('control')])+
        b''.join(symbols[k].to_bytes(2,'little') for k in ('BIGMSG','BADMSG'))+fixture)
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
        t.expect(r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> ',180)
        (w/"armed").touch()
        t.type_command({'direct':'wbig','read':'wread'}.get(case,'submit wjob'))
        message = 'READ ERROR' if case=='read' else 'FILE WILL NOT FIT'
        t.expect(message,60)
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
    return dict(case=case, message=message, queue='$$$.sub' in files, **dict(zip(fields,values)))


def execute(case):
    with tempfile.TemporaryDirectory(dir='/tmp') as td:
        return dict(profile=profile, image=digest, **run(Path(td),case))


with ThreadPoolExecutor(max_workers=4 if rc else 1) as pool:
    for record in pool.map(execute,cases):
        print(json.dumps(record),flush=True)
