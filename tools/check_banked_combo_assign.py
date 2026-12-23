"""Boot on private copies of the two official 3.6.0 Combo images."""
import argparse
import os
from pathlib import Path
import struct
import shutil
from tempfile import TemporaryDirectory
import time

from check_banked_combo import geometry
from check_banked_slices import outside
from check_banked_usb import Terminal, PROMPT, SIZE, check, ide_header


def exercise(lab, kit, kind, work, fat32=None):
    prefix, stride = geometry(kind)
    combo = (lab/(kind+'_combo.img')).read_bytes()
    system = (kit/(kind+'_banked.img')).read_bytes()
    check(len(combo)==prefix+6*stride and len(system)==stride, 'unexpected geometry')
    ide = work/'test.ide'
    with ide.open('xb') as f:
        f.write(ide_header(bytes(SIZE),116))
        f.write(combo)
        f.write(system)
        f.truncate(1024+116*SIZE)
    start = len(combo)+1024
    guard = outside(ide, start, start+stride)
    sd = work/'test.sd'
    # Distinguish the two copies at the same slice and LBA.
    base = 16384 if kind=='hd1k' else 131072
    sd_copy = bytearray(combo)
    marker = sd_copy.index(b'\0ASSIGN  COM',prefix+base,prefix+base+16384)
    sd_copy[marker+1:marker+9] = b'SDCHECK '
    with sd.open('xb') as f:
        f.write(sd_copy)
        f.truncate(128<<20)
    sd_guard = outside(sd,0,0)
    exe = lab/'rc2014-usb'
    os.environ.pop('RC2014_USB0',None)
    if fat32:
        usb = work/'test.usb'
        shutil.copyfile(fat32, usb)
        os.environ['RC2014_USB0'] = str(usb)
    term = Terminal(exe,work,command=[str(exe),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),
                                     '-i',str(ide),'-S',str(sd)])

    def send(keys):
        for c in keys.encode():
            time.sleep(.15)
            os.write(term.master,bytes([c]))

    def boot(key):
        term.expect(r'Boot \[H=Help\]:',30)
        send('2.6\r')
        term.expect('Enter = auto',20)
        send(key)
        term.expect(PROMPT,120)

    def cmd(line, marker):
        print(kind,line,flush=True)
        term.type_command(line)
        if isinstance(marker,list):
            for pattern,keys in marker:
                term.expect(pattern,45)
                send(keys)
        else:
            term.expect(marker,70)
        term.expect(PROMPT,150)

    try:
        boot('\r')
        cmd('big','PASS 64512')
        cmd('assign /l',r'(?s)IDE0:0-63.*SD0:0-14.*MD0:0')
        cmd('assign',r'(?s)A:=IDE0:6.*D:=IDE0:0.*E:=IDE0:1.*F:=IDE0:2.*G:=IDE0:3.*H:=IDE0:4.*I:=IDE0:5')
        cmd('config /show',f'A: +{kind.upper()} +8 MiB +IDE0 +Slice 6')
        cmd('assign j:=ide0:6','already assigned')
        cmd('assign j:=ide0:64','Incompatible')
        cmd('assign j:=sd0:15','Incompatible')
        cmd('assign a:=','protected')
        cmd('config /set k ide0 63','Drive changed')
        cmd('assign k:','K:=IDE0:63')
        cmd('assign d:=e:','D:=IDE0:1')
        cmd('assign e:=,l:=ide0:0','L:=IDE0:0')
        cmd('assign b:', 'B:=MD0:0')
        cmd('assign b:=', 'B:=')
        cmd('assign m:=md0:','M:=MD0:0')
        cmd('assign c:=md1:', 'C:=MD1:0')
        cmd('assign n:=md1:', 'already assigned')
        cmd('config /show', 'C: +ROM384 +384 KiB +MD1 +ROM disk')
        cmd('pip c:=a:ver.com[ov]', 'DESTINATION DRIVE IS R/O')
        cmd('assign c:=', 'C:=')
        ready = r'Your choice: \[ \]\x08\x08'
        if kind == 'hd512':
            cmd('config',[(ready,'C'),('Physical device','02\r'),(ready,'A'),('Disable','O'),
                          (ready,'+'),('Add which','C'),('ROM384','A'),('C +ROM disk 384 KiB',''),
                          (ready,'S'),('02: +C +MD1 +ROM disk',''),('Physical device','\r'),
                          (ready,'\x03')])
        else:
            cmd('config /set c rom', 'Drive changed')
        cmd('dir c:fat.com','FAT +COM')
        if fat32:
            cmd('c:fat dir 5:/','SIGM')
            cmd('c:fat md 5:/WBWTEST',r'\r\n')
            cmd('c:fat copy a:ver.com 5:/WBWTEST/',r'1 File\(s\) Copied')
            cmd('c:fat ren 5:/WBWTEST/VER.COM 5:/WBWTEST/T.COM',r'1 File\(s\) Renamed')

        cmd('config',[(ready,'C'),('Physical device','09\r'),(ready,'A'),('Disable','N'),
                      ('HBIOS unit','4\r'),('Slice \\[0-63','0\r'),(ready,'S'),
                      ('09: +J +SD0 +Fixed slice 0',''),('Physical device','\x03'),(ready,'\x03')])
        cmd('assign j:','J:=SD0:0')
        cmd('dir j:sdcheck.com','SDCHECK +COM')
        cmd('config /save','Drive assignments saved')
        term.type_command('reboot /c')
        boot('6')
        cmd('max62','62 KiB COM passed')
        cmd('assign c:', 'C:=MD1:0')
        cmd('dir c:fat.com','FAT +COM')
        cmd('pip c:=a:ver.com[ov]', 'DESTINATION DRIVE IS R/O')
        if fat32:
            cmd('c:fat dir 5:/WBWTEST/','T.COM')
            cmd('c:fat copy 5:/WBWTEST/T.COM a:BACK.COM',r'1 File\(s\) Copied')
            cmd('c:fat del 5:/WBWTEST/T.COM',r'1 File\(s\) Deleted')

        cmd('assign',r'(?s)D:=IDE0:1.*J:=SD0:0.*K:=IDE0:63.*L:=IDE0:0.*M:=MD0:0')
        cmd('dir j:sdcheck.com','SDCHECK +COM')
        cmd('pip a:sample.com=l:assign.com[ov]',r'\r\n')
        cmd('dir a:sample.com','SAMPLE +COM')
        term.type_command('reboot /w')
        term.expect(r'Boot \[H=Help\]:',30)
    finally:
        term.close()
        (work/'console.log').write_bytes(term.data)
    check(outside(ide,start,start+stride)==guard,'changed another slice')
    check(outside(sd,0,0)==sd_guard,'changed SD')
    # Compare whole 128-byte records independently of the CP/M 3 last-byte
    # field. Both COM files fit in one directory entry with 4 KiB blocks.
    def extract(raw, name):
        for pos in range(base,base+(32768 if kind=='hd1k' else 16384),32):
            row = raw[pos:pos+32]
            if row[:12] != b'\0'+name.ljust(8)+b'COM':
                continue
            blocks = struct.unpack_from('<8H',row,16)
            data = b''.join(raw[base+i*4096:base+(i+1)*4096] for i in blocks if i)
            check(0 < row[15]*128 <= len(data),'bad file size')
            return data[:row[15]*128]
        raise AssertionError('missing '+name.decode())

    with ide.open('rb') as f:
        f.seek(start)
        result = f.read(stride)
        actual = extract(result,b'SAMPLE')
        if fat32:
            check(extract(result,b'BACK') == extract(system,b'VER'), 'FAT round trip differs')
            print('PASS ROM FAT.COM, cross-TPA round trip and byte comparison')
    check(extract(combo[prefix:prefix+stride],b'ASSIGN')==actual,'wrong slice contents')
    print('PASS',kind,'native assignments and reboot',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path,help='Combo images, RCZ80_std.rom and rc2014-usb')
    parser.add_argument('kit',type=Path,help='new Banked slice images')
    parser.add_argument('kind',choices=['hd1k','hd512'])
    parser.add_argument('--fat32',type=Path,help='copy of the SIGM FAT32 fixture to exercise ROM FAT.COM')
    args=parser.parse_args()
    with TemporaryDirectory() as folder:
        exercise(args.lab.resolve(),args.kit.resolve(),args.kind,Path(folder),args.fat32)
