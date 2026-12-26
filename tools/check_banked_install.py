"""Exercise the native installer on a temporary RomWBW Combo (never a real device)."""
import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

from check_banked_combo import geometry
from check_banked_slices import outside
from check_banked_usb import Terminal, PROMPT, SIZE, check, ide_header


def files(raw, start, count):
    result = {}
    for pos in range(start,start+count*32,32):
        row = raw[pos:pos+32]
        if row[0] == 229:
            continue
        name = bytes(row[:12])
        n = ((row[12] & 1)*128+row[15])*128
        blocks = struct.unpack('<8H',row[16:])
        contents = b''.join(raw[start+b*4096:start+(b+1)*4096] for b in blocks if b)
        result.setdefault(name,[]).append(((row[14],row[12]),contents[:n]))
    return {name:b''.join(blob for _,blob in sorted(parts)) for name,parts in result.items()}


def exercise(w, lab, kit, kind, host, upgrade, previous_kit=None):
    prefix,stride = geometry(kind)
    modern = kind == 'hd1k'
    start,entries = (16384,1024) if modern else (131072,512)
    kernel = 131072 if modern else 0
    bank = host != 'stock'
    image = (kit/(kind+'_banked.img')).read_bytes()
    combo = (lab/(kind+'_combo.img')).read_bytes()
    check(len(image)==stride and len(combo)==prefix+6*stride,'Combo size')
    ide = w/'disk.ide'
    pos = 1024+prefix+6*stride
    base = 1024+prefix+7*stride
    (w/'diskdefs').write_text(f"""diskdef inst
 seclen 512
 tracks {stride//8192}
 sectrk 16
 blocksize 4096
 maxdir {entries}
 skew 0
 boottrk {start//8192}
 os 2.2
end
""")

    def copy(disk, source, name):
        subprocess.run(['cpmcp','-T','raw','-f','inst',disk,str(source),name],cwd=w,check=True)

    with ide.open('wb') as f:
        f.write(ide_header(bytes(SIZE),116))
        f.write(combo)
        f.write(image)
        if upgrade:
            prior = (previous_kit/(kind+'_banked.img')).read_bytes() if previous_kit else image
            check(len(prior)==stride,'prior image geometry')
            old = bytearray(prior)
            old[kernel+120*512] ^= 1
            old[kernel+41*512:kernel+42*512] = bytes([73])*512
            for name in (b'STARTUP SUB',b'VER     COM'):
                index = old.index(b'\0'+name,start,start+entries*32)
                block = struct.unpack_from('<H',old,index+16)[0]
                old[start+block*4096+(127 if name.startswith(b'START') else 0)] ^= 1
            (w/'old.img').write_bytes(old)
            (w/'personal').write_bytes(bytes(range(256))*30)
            copy('old.img',w/'personal','9:PERSONAL.TXT')
            old = (w/'old.img').read_bytes()
            f.write(old)
        f.truncate(1024+116*SIZE)
    with ide.open('r+b') as f:
        f.seek(pos)
        (w/'a.img').write_bytes(f.read(stride))
        for name in ('INSTALL.COM','BANKED.PAK'):
            copy('a.img',kit/kind/name,'0:'+name)
        f.seek(pos)
        f.write((w/'a.img').read_bytes())
    exe = lab/'rc2014-usb'
    cmd = [str(exe),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',str(ide)]
    term = Terminal(exe,w,command=cmd)

    def send(s):
        for c in s.encode():
            time.sleep(.24)
            os.write(term.master,bytes([c]))

    def expect(s,t=360):
        result = term.expect(s+'|Refused|Missing,|Disk or verification|Insufficient|INSTALL unit',t)
        check(re.search(s,result),term.data[-300:])
        print(kind,host,upgrade,s,flush=True)

    def boot(which, low):
        expect(r'Boot \[H=Help\]:')
        send('2.'+which+'\r')
        if which != '0':
            expect('Enter = auto')
            # The selector has a short window on an unthrottled emulator.
            # Reply immediately and verify the selected layout before any writes.
            os.write(term.master, b'6' if low else b'\r')
            expect('62K / manual' if low else '63K / qualified RCZ80', 30)
            expect(PROMPT)
        else:
            expect('A>')

    try:
        boot('6' if bank else '0',host=='62')
        guard = outside(ide,base,base+stride)
        if not bank:
            send('i:\r')
            expect('I>')

        def command(line):
            if bank:
                term.type_command(line)
            else:
                send(line+'\r')

        if not bank:
            # Reject a protected slice, an occupied slot and a blank upgrade.
            for line,marker in [('install 2.0','INSTALL unit'),('install 2.6','Refused'),
                                ('install 2.8 /upgrade','Refused')]:
                command(line)
                expect(marker)
                expect('I>')
        command('install 2.7'+(' /upgrade' if upgrade else ''))
        expect('Checking destination')
        expect('Checking BANKED',500)
        expect('Y/N',900)
        send('y')
        expect('Writing system',900)
        expect('Installation verified')
    finally:
        term.close()
    check(guard==outside(ide,base,base+stride),'adjacent disk changed')
    with ide.open('rb') as f:
        f.seek(base)
        actual = f.read(stride)
    expected = bytearray(image)
    if upgrade:
        for n in [0,4,27,28,29,30,31,32,33,34,41,42]:
            a = kernel+512*n
            expected[a:a+512] = old[a:a+512]
    check(actual[:start]==expected[:start],'boot area')
    wanted = files(expected,start,entries)
    if upgrade:
        previous = files(old,start,entries)
        protected = {b'STARTUP SUB', b'SYSTEM  NDR', b'WORK    NDR', b'DISK    FDB',
                     b'SUPPDISKFDB', b'SUPPDISKFDF'}
        for key, value in previous.items():
            if key not in wanted or key[0] or key[1:] in protected:
                wanted[key] = value
    got = files(actual,start,entries)
    check(got==wanted,[k for k in got.keys()|wanted.keys() if got.get(k)!=wanted.get(k)])
    term = Terminal(exe,w,command=cmd)
    try:
        low = host=='62' or (upgrade and not bank)
        boot('7',low)
        term.type_command('max62' if low else 'big')
        expect('62 KiB COM passed' if low else 'PASS 64512')
    finally:
        term.close()
    print('PASS',kind,host,'upgrade' if upgrade else 'new',flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    parser.add_argument('kit',type=Path)
    parser.add_argument('kind',choices=['hd1k','hd512'])
    parser.add_argument('host',choices=['stock','62','63'])
    parser.add_argument('--upgrade',action='store_true')
    parser.add_argument('--previous',type=Path,help='directory of prior raw Banked slices')
    args = parser.parse_args()
    if args.previous and not args.upgrade:
        parser.error('--previous requires --upgrade')
    with TemporaryDirectory() as folder:
        exercise(Path(folder),args.lab.resolve(),args.kit.resolve(),args.kind,args.host,args.upgrade,args.previous)
