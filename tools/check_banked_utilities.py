#!/usr/bin/env python3
"""Run the packaged utilities on isolated, disposable cpmsim sets."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from hashlib import md5, sha256
import json
import os
from pathlib import Path
import pty
import re
import select
import shutil
import subprocess
import sys
import tempfile
import time
import tty

import banked_disk_set as sets
from check_banked_commands import ROW
from check_banked_calls import ROOT, check

TEXT = b'Banked text test\r\n'.ljust(128,b'\x1a')
PROGRAM = b'        CSEG\r\n        LD C,9\r\n        LD DE,MSG\r\n        CALL 5\r\n        JP 0\r\nMSG:    DB "TEST PROGRAM$"\r\n        END\r\n\x1a'
PATCH = b'INPUT SAMPLE.TXT\r\nOUTPUT FIXED.TXT\r\n00: 42 61 -> 62 61\r\n\x1a'
ANSI = re.compile(rb'\x1b(?:\[[0-9;?]*[A-Za-z]|D)')


def check_display(raw, cmd, ansi):
    # Replay the subset used by these probes, up to the first bottom-row scroll.
    # Start with dirty cells so that omitting erase cannot silently pass.
    screen = [['?']*80 for _ in range(24)]
    row = col = 0
    visible = True
    raw = raw[raw.index(b'\x1b[?25l'):]
    tokens = re.compile(rb'\x1b(?:\[[0-9;?]*[A-Za-z]|[=Y]..|.)|.',re.S)
    for token in tokens.findall(raw):
        if token in (b'\r',b'\n',b'\x1bD'):
            break
        if token in (b'\x1a',b'\x1bJ',b'\x1b[2J'):
            screen = [[' ']*80 for _ in range(24)]
            if token == b'\x1a':
                row = col = 0
        elif token in (b'\x1bH',b'\x1b[H'):
            row = col = 0
        elif token[:2] in (b'\x1b=', b'\x1bY'):
            row,col = token[2]-32,token[3]-32
        elif token.startswith(b'\x1b[') and token.endswith(b'H'):
            row,col = [int(v)-1 for v in token[2:-1].split(b';')]
        elif token == b'\x1b[E':
            row += 1
            col = 0
        elif token == b'\x1b[K':
            screen[row][col:] = [' ']*(80-col)
        elif token in (b'\x1b[?25l',b'\x1b[?25h'):
            visible = token.endswith(b'h')
        elif len(token)==1 and 32 <= token[0] < 127:
            screen[row][col] = chr(token[0])
            col += 1
        else:
            check(token in (b'\x1b[r',b'\x1b[1;24r'),repr(token))
    lines = [''.join(line).rstrip() for line in screen]
    expected = 'Banked' if cmd=='s' else 'Zanked'
    check(lines[0]=='TED  SAMPLE.TXT' and lines[1]==expected+' text test'
          and not any(lines[2:22]) and visible and (row,col)==(1,int(cmd==b'Z')),
          (cmd,lines[:3],row,col,visible))


def run(kit, image, simulator, work):
    key = image.relative_to(kit/'factory')
    ansi = key.parts[0] == 'ansi'
    split = int(key.name,16)
    disks = work/'disks'
    receipt = json.loads((kit/'manifests'/key.with_suffix('.json')).read_text())
    sets.install(image, receipt, disks)
    shutil.copyfile(ROOT/'sdk/banked/diskdefs',work/'diskdefs')
    def cpm(drive, *args):
        subprocess.run(['cpmcp','-T','raw','-f','banked',disks/f'drive{drive}.dsk',*args],
                       cwd=work,check=True)
    for name, data in [('sample.txt',TEXT),('sample.mac',PROGRAM),('test.pat',PATCH)]:
        (work/name).write_bytes(data)
        cpm('h', name,'0:')
    # A disposable SDK package whose provider ID differs from its filename.
    sdk = ROOT/'sdk/banked'
    subprocess.run(['z80asm','-fb','-ocounter.bin',sdk/'counter.mac'],cwd=work,
                   stdout=subprocess.DEVNULL,check=True)
    subprocess.run([sys.executable,'-B',sdk/'leaf.py','pack','COUNTER','TICK',
                    'counter.bin','counter.rsx','--fixup','1'],cwd=work,
                   stdout=subprocess.DEVNULL,check=True)
    cpm('h','counter.rsx','0:')
    # Keep the TPA test on disposable media only.
    demo = kit/'source/demo'/key.parts[1]/key.parts[2]/'driveb.dsk'
    subprocess.run(['cpmcp','-T','raw','-f','banked',demo,'0:big.com','big.com'],
                   cwd=work,check=True)
    check((work/'big.com').stat().st_size==63488, 'TPA fixture length')
    cpm('h','big.com','0:')
    master, slave = pty.openpty()
    tty.setraw(slave)
    steps = []
    def prompt(mark):
        b = mark.encode()+b'> '
        return ROW(b+b'_ ')+ROW(b) if ansi else b'\r'+b+b'_ \r'+b
    def send(keys, expect='', end='H0'):
        raw = keys if isinstance(keys,bytes) else (keys+'\r').encode()
        os.write(master,raw)
        suffix = prompt(end) if isinstance(end,str) else end
        # Full-screen menus can leave the cursor above the last row.
        def complete():
            if not ansi or not isinstance(end,str):
                return output.endswith(suffix)
            return re.sub(rb'\x1b\[[0-9]+;',b'\x1b[24;',bytes(output[-240:])).endswith(suffix)
        output = bytearray()
        deadline = time.monotonic()+15
        while time.monotonic()<deadline and len(output)<500000:
            if select.select([master],[],[],.05)[0]:
                output.extend(os.read(master,16384))
                if suffix and complete():
                    break
            elif output and not suffix and expect.lower().encode() in ANSI.sub(b"",output).lower():
                break
        if keys in ('s',b'Z'):
            check_display(bytes(output),keys,ansi)
        clean = ANSI.sub(b'',output).decode('ascii','replace')
        if not complete() or expect.lower() not in clean.lower():
            raise ValueError(f'{key} {keys!r} wanted {expect!r} / {end!r}: {clean[-400:]!r}')
        steps.append(str(keys))
        return clean

    proc = subprocess.Popen([simulator,'-z','-m','00','-d','disks'],cwd=work,
                            stdin=slave,stdout=slave,stderr=slave)
    try:
        send(b'',end=b'Enter: boot\r\n')
        banner = send(b'\r','B: utilities','B31')
        check('Try HELP,' in banner, 'startup instructions')
        send('config','Configuration options:',b'')
        send(b'C','800 KiB',b'')
        send(b'\r','Your choice:',b'')
        send(b'D','Installed volumes',b'')
        send(b'\r','Your choice:',b'')
        send(b'F','Prompt (',b'')
        send('Test>','Save for cold boot?',b'')
        send(b'N','Configuration options:',b'')
        send(b'S','Enter assignments',b'')
        send(b'\r','Your choice:',b'')
        send(b'\x03','','B31')
        for command in ('config','fdb'):
            if command=='config':
                send(command,'Configuration options:',b'')
                send(b'E','Entries: 108',b'')
            else:
                send(command,'Entries: 108',b'')
            send('q','','B31')
        send('dup','Format a disk',b'')
        send(b'C','Check a disk',b'')
        send(b'H','All tracks checked',b'')
        send(b'\r','Your choice:',b'')
        send(b'\x03','','B31')
        send('help stat','Banked storage and memory',b'')
        send(b'Q','','B31')
        for cmd, expect in [('path','B0:'),('ver','1.0.3'),('cpx list','TPA available: 62K'),
                            ('cpx load rcp','unavailable'),('cpx unload rcp','unavailable'),('rsx /l','NDR'),
                            ('stat log','Checks passed'), ('config /media','MMF017@15+80'),
                            ('config /show','800 KiB'),('mount /l','drivep.dsk +80 tracks'),
                            ('mount /u a:','No live replacement'),('stat p: dsk:','00332'),
                            ('dup /copy h: b:','Refused'),('dup /copy h: d:','Refused'),
                            ('dup /check d:','All tracks checked'), ('dup /check c:','All tracks checked')]:
            send(cmd,expect,'B31')
        send('config /save b=3','Invalid map','B31')
        send('ndr /load d0:work.ndr','set loaded','B31')
        send('ndr','LAB','B31')
        send('path lab: dev: tools:', 'TOOLS','B31')
        send('lab:',end='B1 [LAB]')
        send('help stat','Banked storage and memory',b'')
        send(b'Q','','B1 [LAB]')
        send('fdb','Entries: 108',b'')
        send('D','catalogue ID',b'')
        send('MMF017','Format details/compare',b'')
        send('Q','Entries: 108',b'')
        send('Q','','B1 [LAB]')
        send('path b0:','B0:', 'B1 [LAB]')
        send('d0:',end='D0')
        reply = send('submit ask','Both lines returned','D0')
        check('PRICE $5' in reply and 'Both lines returned' in reply,'batch input')
        send('b31:',end='B31')
        after_boot = (disks/'driveb.dsk').read_bytes()
        send('dup /copy h: i:', 'confirm',b'')
        send(b'N','Cancelled','B31')
        check((disks/'drivei.dsk').read_bytes()==(image/'drivei.dsk').read_bytes(),'cancel changed disk')
        send('dup /copy h: i:', 'confirm',b'')
        send(b'Y','All tracks checked','B31')
        check((disks/'drivei.dsk').read_bytes()==(disks/'driveh.dsk').read_bytes(),'copy mismatch')
        send('dup /format i:', 'confirm',b'')
        send(b'Y','All tracks checked','B31')
        check((disks/'drivei.dsk').read_bytes()==(image/'drivei.dsk').read_bytes(),'format mismatch')
        send('h0:')
        send('stat mem',f'{64+2*(split//1024)} KiB physical RAM')
        for cmd in ('rsx','cpx','config','dup','mount','ver','admtst','ansitst','vt52tst'):
            help_text = send(cmd+' /help','Usage:')
            for opt in (' /h',' /ver /help /bogus'):
                check(send(cmd+opt,'Usage:').split('Usage:',1)[1] == help_text.split('Usage:',1)[1],cmd+opt)
            send(cmd+' /ver','BetterCP/M Utilities')
        send('ver','BetterCP/M Banked 1.0.3')
        send('ver /banner','CP/M 2.2 Compatible System')
        versions = send('ver /v','RSX: API 2.0')
        check(all(key+': API ' in versions for key in ('CCP','BDOS','BIOS')),versions)
        send('ver /verbose','Invalid usage')
        send('mount /list p:', 'P:  drivep.dsk')
        send('mount','drivep.dsk')
        selected = send('mount /list [a,p]:','A:  drivep.dsk')
        check('P:  drivep.dsk' in selected and 'B:  driveb.dsk' not in selected,selected)
        send('mount /list [p,]:','No live replacement')
        plain = send('stat mem','Maximum loadable COM: 63488 bytes')
        send('stat /help','/PAUSE')
        first = send('stat mem /pause','-- More --',b'')
        check('Maximum loadable' not in first and 'Memory map' in first, 'page one')
        last = send(b' ','Maximum loadable COM: 63488 bytes')
        if not ansi:
            report = first.split('Memory map',1)[1].split('-- More --')[0]
            check(report.count('\n')<=21,'overflow')
            check(report+last.split('\r',2)[2] == plain.split('Memory map',1)[1],'page continuity')
        send('stat /PAUSE MEM','-- More --',b'')
        check('Maximum loadable' not in send(b'q'),'pager exit')
        send('stat /pausex','Invalid option')
        send('stat log /pause','Checks passed')
        for bad in ('load','unload','load counter.foo','load counter extra','list extra'):
            check('RSX updated' not in send('rsx '+bad,'Try RSX /HELP'),bad)
        check('TICK' not in send('rsx list','TPA available: 62K'),'invalid request loaded a provider')
        for load, unload in [('load counter','unload tick'),('load h:counter.rsx','/u tick'),
                             ('counter.rsx','unload tick.rsx')]:
            send('rsx '+load,'RSX updated')
            send('rsx   list ','TICK 1.0')
            send('rsx /l','TPA available: 62K')
            send('rsx '+unload,'RSX updated')
            check('TICK' not in send('rsx list','NDR '),'retired provider listed')
        send('time /provider','RTC80')
        send('time /set 01 00 12 00 00','Cannot set')
        send('pip p0:high.txt=h0:sample.txt')
        send('type p0:high.txt','Banked text test')
        today = date.today().isoformat()
        clock = send('time')
        check(today in clock or date.today().isoformat() in clock,clock)
        send('pip abc.txt=sample.txt')
        send('type abc.txt','Banked text test')
        send('ren def.txt=abc.txt','1 FILES RENAMED')
        send('copy sample.txt p: /v','P0:SAMPLE.TXT')
        send('era def.txt','Erase?',b'')
        send(b'Y','1 FILES ERASED')
        send('search "BANKED" sample.txt /nocase /nohex','Files matched: 1')
        send('crcksum sample.txt','CRC32')
        send('md5sum sample.txt',md5(TEXT).hexdigest())
        send('dump sample.txt','42 61 6E 6B')
        send('patch test.pat','full verification passed')
        send('w sample.txt output.txt','written to host')
        send('r output.txt again.txt','written to CP/M')
        send('type again.txt','Banked text test')
        for cmd, ext, left, right in [('cr','tzt','i','l'),('lzh','tyt','j','m'),('sq','tqt','k','n')]:
            send(f'{cmd} sample.txt {left}:','complete.')
            send(f'{"usq" if cmd=="sq" else "un"+cmd} {left}:sample.{ext} {right}:','complete.')
            send(f'compare sample.txt {right}:sample.txt','FILES IDENTICAL')
        send('noah /add h:demo.lbr h:sample.txt','1 file added')
        send('noah /test h:demo.lbr','CRC OK')
        send('h:')
        send('help stat','Banked storage and memory',b'')
        send(b'Q')
        send('help pip','File and device transfer',b'')
        send(b'Q')
        send('help config','Active drives and saved maps',b'')
        send(b'Q')
        send('fdb','Entries: 108',b'')
        send('q')
        send('ed sample.txt','*',b'')
        send('a','*',b'')
        send('b#t','Banked text test',b'')
        send('q','Y/N',b'')
        send(b'Y')
        send('zsm4 sample=sample','Errors: 0')
        send('link sample[a]','CODE SIZE')
        send('sample','TEST PROGRAM')
        send('dlink second sample','report captured')
        send('dsym second.log','complete.')
        send('dasm sample.com','ZILOG',b'')
        send('d100,110','0E09',b'')
        send('g')
        send('ddt sample.txt','0180 0100',b'')
        send('d100,10f','42 61',b'')
        send('g0')
        for cmd in ('admtst','ansitst','vt52tst'):
            send(cmd+' bogus','Invalid usage.')
            page = send(cmd,'Press a key',b'')
            check('Marker: row 5, column 10' in page,cmd+' position')
            send(b' ','parser reset unavailable',b'')
            if cmd=='admtst':
                send(b' ','Movement:',b'')
                send(b' ','cursor query unavailable',b'')
                send(b' ','Keyboard:',b'')
                send(b'A:[]','keyboard checks passed')
            else:
                if cmd=='vt52tst':
                    send(b' ','VT52 erase tests',b'')
                send(b' ','exercise complete')
        send('ted sample.txt','TED>',b'')
        send('s','Banked text test',b'')
        send(b'Z','Zanked',b'')
        send(b'\x0bX','replace?',b'')
        send(b'Y')
        send('type sample.txt','Zanked text test')
        send('ted sample.txt','TED>',b'')
        send('S','Zanked text test',b'')
        send(b'Q','Qanked',b'')
        send(b'\x0bQ','Discard changes?',b'')
        send(b'Y')
        send('type sample.txt','Zanked text test')
        send('dir','SAMPLE')
        send('big','62 KiB COM passed')
        send('bye /y','System halted',b'')
        check(proc.wait(timeout=5)==0,'halt')
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    check((disks/'driveb.dsk').read_bytes()==after_boot,'B changed after startup')
    for name in 'acdefg':
        check((disks/f'drive{name}.dsk').read_bytes()==(image/f'drive{name}.dsk').read_bytes(),name)
    for drive in 'lmnp':
        cpm(drive,'0:sample.txt',drive+'.out')
        check((work/(drive+'.out')).read_bytes()==TEXT,drive)
    cpm('h','0:fixed.txt','fixed.out')
    check((work/'fixed.out').read_bytes()==b'b'+TEXT[1:],'PATCH content')
    return dict(profile=str(key),steps=len(steps),script=sha256(json.dumps(steps).encode()).hexdigest(),
                manifest=sha256(json.dumps(receipt,sort_keys=True).encode()).hexdigest())


if __name__ == '__main__':
    kit, sim = (Path(v).resolve() for v in sys.argv[1:3])
    def trial(path):
        with tempfile.TemporaryDirectory() as tmp:
            return run(kit,path,sim,Path(tmp))
    cases = sorted((kit/'factory').glob(sys.argv[3] if len(sys.argv)>3 else '*/*/*'))
    check(len(cases)==8 if len(sys.argv)==3 else bool(cases),'profile count')
    with ThreadPoolExecutor(max_workers=4) as pool:
        print(json.dumps(list(pool.map(trial,cases)),indent=2))
