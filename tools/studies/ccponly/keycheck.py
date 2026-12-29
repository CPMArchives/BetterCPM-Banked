"""Exercise the same real console on the matched control, PR 119 and new host."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import time
import termios

from check_banked_cpx import SIZE, Terminal, ide_header

CASES = [
    ('echo Z', 'Z'),
    ('echo abcdefghijklmnopqrstuvwxyz', 'abcdefghijklmnopqrstuvwxyz'),
    ('echo ac\x13b', 'abc'),
    ('echo abc\x13\x16D', 'abD'),
    ('echo abcd\x13\x13\x07', 'abd'),
    ('echo abcX\x08', 'abc'),
    ('echo first last\x01\x14', 'first'),
    ('echo here end\x01\x06!', 'here end!'),
    ('echo stop\x18echo cleared', 'cleared'),
    ('echo recall', 'recall'),
    ('\x0b', 'recall'),
    ('var test=Works', ''),
    ('echo %TEST%', 'Works'),
    ('poke 100 41 42', ''),
    ('peek 100 101', '0100: 41 42'),
    ('dir /ver', 'Resident RCP'),
]


def run(image, sim, mode, lab, timed, split, stock=False):
    rc = mode.startswith('r')
    with TemporaryDirectory() as td:
        w = Path(td)
        with image.open('rb') as f:
            raw = f.read(SIZE)
        cmd = [str(sim.resolve())]
        if rc:
            (w/'s.ide').write_bytes(ide_header(raw)+raw)
            cmd += ['-b','-a','-f','-r',str((lab/'RC2014/RCZ80_std.rom').resolve()),'-i','s.ide']
        else:
            (w/'disks/images').mkdir(parents=True)
            (w/'disks/drivea.dsk').write_bytes(raw)
        t = Terminal(sim.resolve(), w, command=cmd)
        rows = []
        try:
            if rc:
                t.expect(r'Boot \[H=Help\]:',90)
                time.sleep(.45)
                os.write(t.master,b'2')
                time.sleep(.25)
                os.write(t.master,b'\r')
                t.expect('Enter = auto',60)
                os.write(t.master,b'6' if mode=='rl' else b'\r')
            t.expect('Enter: boot',60)
            os.write(t.master,b'\r')
            prompt = r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
            t.expect('A0:INFO',360)
            t.expect(prompt,120)
            if 'TEST_HISTORY' in os.environ:
                assert (w/'cold.trace').read_text() == os.environ['TEST_HISTORY']
            if mode=='cm':
                assert b'MMS active' in t.data
            if mode=='rm':
                for cmd in ['assign m:=md0:', 'assign m:=', 'mmsinit']:
                    t.type_command(cmd)
                    t.expect(prompt,240)
                assert b'MMS active' in t.data
            flags = termios.tcgetattr(t.master)
            flags[0] &= ~(termios.IXON | termios.IXOFF)
            flags[3] &= ~termios.IEXTEN
            termios.tcsetattr(t.master,termios.TCSANOW,flags)
            trace = w/'keys.trace'
            def read():
                if not timed:
                    return []
                return [list(map(int,x.split())) for x in trace.read_text().splitlines()] if trace.exists() else []
            cases = CASES[:-1] if stock else CASES[:]
            if os.getenv('HISTORY'):
                cases += [('echo priorONE','priorONE'), ('echo priorTWO','priorTWO'),
                          ('\x0b\x0b','priorONE'), ('\x0b\x0b\x0a','priorONE'),
                          ('\x0b\x0aecho live','live'), ('echo %TEST%','Works')]
                if rc:
                    cases[-3:-1] = [('\x0b','priorONE'), ('\x0b\x18echo live','live')]
            if os.getenv('LF_PROBE'):
                cases = [('echo priorONE','priorONE'), ('echo priorTWO','priorTWO'),
                         ('\x0b\x0b','priorONE'), ('\x0b\x0b\x0a','')]
            if os.getenv('KEYLIMIT'):
                assert not rc and not timed
                cases = [('echo '+'Z'*122,'Z'*122),
                         ('echo '+'A'*122+'X','A'*122)]
            if split:
                cases = [('b2stat','+')]+cases+[('b2stat','-')]
            for line,expected in cases:
                start = len(t.data)
                before = len(read())
                if len(line)==128:
                    # The 128th key has no echo. Pace the accepted prefix.
                    for n,c in enumerate(line[:127],1):
                        os.write(t.master,c.encode())
                        t.expect(re.escape(line[:n]),10)
                    time.sleep(.05)
                    os.write(t.master,line[-1].encode()+b'\r')
                elif any(ord(c)<32 for c in line):
                    for ch in line:
                        if rc and ord(ch)<32:
                            time.sleep(.6)
                        os.write(t.master,ch.encode())
                        if ch != '\x16' and not (ch == '\x0b' and line.endswith('echo disabled')):
                            t.expect(r'\rA0 \[ROOT\]> [^\r\n]*\rA0 \[ROOT\]> ',30)
                        time.sleep(1.0 if rc and ch=="\x16" else .04 if rc else .01)
                    os.write(t.master,b'\r')
                else:
                    t.type_command(line)
                if line.startswith('peek '):
                    t.expect('quit',120)
                    os.write(t.master,b'\x03')
                t.expect(prompt,180 if rc else 10)
                body = t.data[start:t.cursor].decode('latin1').replace('\r','').split('\n',1)[-1]
                result = body.split('A0 [ROOT]>')[0].strip()
                if expected and (expected not in result if line.startswith(('peek ','dir ')) else expected != result):
                    raise ValueError((line,expected,result,body[-140:]))
                row = dict(command=line,reply=result[:60])
                if timed:
                    for _ in range(100):
                        samples = read()[before:]
                        if len(samples) >= len(line)+1:
                            break
                        time.sleep(.005)
                    assert [r[0] for r in samples] == list((line+'\r').encode()), (line,samples)
                    row.update(edit=sum(r[1] for r in samples[:-1]), enter=samples[-1][1],
                               changes=sum(r[2] for r in samples), keys=sum(r[3] for r in samples),
                               monitors=sum(r[4] for r in samples))
                rows.append(row)
                print(repr(line),repr(result[:25]),flush=True)
        finally:
            t.close()
        return dict(disk=hashlib.sha256(image.read_bytes()).hexdigest(),rows=rows)


if __name__=='__main__':
    mode,root,lab,out,kind = sys.argv[1:6]
    lab = Path(lab)
    folder = Path(root)/('plain' if mode.endswith('p') else 'enabled')
    image = folder/('Banked-Boot.img' if mode.startswith('r') else
                    '62/disks/drivea.dsk' if mode=='cl' else 'disks/drivea.dsk')
    timed = len(sys.argv)>6
    sim = Path(sys.argv[6]) if timed else lab/('RC2014/rc2014-usb' if mode.startswith('r') else 'Banked-linear/cpmsim')
    result = run(image,sim,mode,lab,timed,kind in ("move","opt"),kind=="stock")
    Path(out).write_text(json.dumps(result,indent=1)+'\n')
    print('PASS',mode,kind)
