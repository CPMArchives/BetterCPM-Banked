"""Extra cold-boot, ordering, length and CRC checks on cpmsim clones."""
import sys,os,json,shutil,tempfile,subprocess
from pathlib import Path
P=Path.cwd()
sys.path.insert(0,str(P/'source/tools'))
from test_romwbw_system import Terminal
k=sys.argv[1]
profile='cpmsim'+k
w=Path((P/(profile+'.final')).read_text().splitlines()[0])
source=(w/'disks/drivea.dsk').read_bytes()
meta=json.loads((P/('cpmsim-'+k+'-build')/'full-map.json').read_text())
cfg=source.index(b'\0ASSOC   CFG',131072,147456)
cfg=131072+4096*int.from_bytes(source[cfg+16:cfg+18],'little')
sim=Path(os.environ['ECP_PLATFORM']).resolve()/'Banked-linear/cpmsim'
prompt=r'\r[A-P][0-9]+[^\r\n]*> _ \r[A-P][0-9]+[^\r\n]*> '
big='PASS 64512' if k=='63' else '62 KiB COM passed'
for scenario in ['cold','config','overlay','new','bak','full']:
    work=Path(tempfile.mkdtemp(dir=P))
    shutil.copytree(w/'disks',work/'disks')
    media=work/'disks/drivea.dsk'
    def flip(offset):
        with media.open('r+b') as f:
            f.seek(offset)
            f.write(bytes([source[offset]^1]))
    if scenario=='config':flip(cfg+8)
    if scenario in ('new','bak'):
        shutil.copyfile(w/'diskdefs',work/'diskdefs')
        (work/'sentinel').write_bytes(b'PREEXISTING'.ljust(128,b'!'))
        def transfer(a,b):
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(media),a,b],
                           cwd=work,check=True)
        transfer('sentinel','0:assoc.'+scenario)
    t=Terminal(sim,work,command=[str(sim)])
    def test(command,marker):
        start=len(t.data)
        t.type_command(command)
        t.expect(prompt,12)
        text=t.data[start:].decode('latin1').split('\r\n',1)[-1]
        print(command,repr(text[-135:]),flush=True)
        assert marker in text and 'PDS invalid' not in text
        return text
    try:
        t.expect(prompt,12)
        test('config /show','A:')
        test('a4:','A4>')
        if scenario=='cold':
            test('edge.bin',big)
            test('config /assoc','CWS BIG     1')
            test('edge.bin',big)
            test('config /assoc bin 0','Association saved')
            test('edge.bin','?')
            test('config /assoc bin 1','Association saved')
            test('edge.bin',big)
            test('edge.bin '+'x'*107,big)
            test('edge.bin '+'x'*108,'TAIL TOO LONG')
            test('config /assoc bin -','Association saved')
            test('edge.bin','?')
            test('config /assoc bin c big','Association saved')
            test('path a7: a0:','A7:')
            test('a4:pathchk','?')
            test('pathchk',big)
            test('zrun',big)
            test('zrun.sub','QUEUE BUSY')
            test('whoami','HERE=A4')
        elif scenario in ('new','bak'):
            test('config /assoc bin -','registry error')
            test('edge.bin',big)
        elif scenario=='full':
            for ext in ['ONE','TWO','THR']:
                test('config /assoc '+ext+' c big','Association saved')
            test('config /assoc abc c big','CONFIG /ASSOC')
            test('config /assoc one -','Association saved')
            test('config /assoc abc c big','Association saved')
            data=test('config /assoc','CABCBIG     1')
            assert 'CONEBIG' not in data and 'CTWOBIG' in data
            test('edge.bin',big)
        elif scenario=='config':
            test('config /assoc','registry error')
            test('config /assoc bin -','registry error')
            assert big not in test('edge.bin','registry error')
            assert media.read_bytes()[cfg+8]==source[cfg+8]^1
        else:
            test('config /assoc','CWS BIG     1')
            test('edge.bin',big)
            offset=32768+meta['components']['assoc-overlay']['offset']+42
            flip(offset)
            assert big not in test('edge.bin','Association IO')
        test('a0:whoami','HERE=A4')
    finally:
        t.close()
        (P/(profile+'-'+scenario+'.serial')).write_bytes(t.data)
    if scenario in ('new','bak'):
        transfer('0:assoc.'+scenario,'check')
        assert (work/'check').read_bytes()==(work/'sentinel').read_bytes()
        assert media.read_bytes()[cfg:cfg+128]==source[cfg:cfg+128]
print('COMPLETE')
