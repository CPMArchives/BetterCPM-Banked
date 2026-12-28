"""Exercise disposable Banked media. Use --rom for a raw RomWBW boot image."""
import argparse
from pathlib import Path
import os
import subprocess
import time
from tempfile import TemporaryDirectory


from check_banked_calls import assemble, check
from check_banked_hbios_62k import ide_header
from romwbw_media import DIRECTORY, DISKDEFS, SIZE
from test_romwbw_system import Terminal


def prepare(work, image):
    with image.open('rb') as stream:
        (work/'boot.img').write_bytes(stream.read(SIZE))
    (work/'diskdefs').write_text(DISKDEFS)

    def cpm(tool, *args):
        subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw','boot.img',*args],
                       cwd=work,check=True)

    def put(name, data):
        (work/name).write_bytes(data)
        cpm('cpmcp',name,'0:'+name)

    put('NOTE.TXT',b'Ordinary document\r\n'.ljust(128,b'\x1a'))
    put('PAIR.BIN',bytes(range(256)))
    put('GAP.BIN',bytes(128))
    put('OBSERVE.COM',assemble(work,'z80asm','observe',"""        ASEG
        ORG 0100H
        LD HL,0180H
        LD B,0
LOOP:   LD A,(HL)
        CP B
        JP NZ,0
        INC HL
        INC B
        JR NZ,LOOP
        LD DE,OK
        LD C,9
        JP 5
OK:     DB 'Application bytes OK$'
        END
""",256)[0])
    # Keep the advertised record but remove its block on this disposable copy.
    disk=bytearray((work/'boot.img').read_bytes())
    gap=next(i for i in range(DIRECTORY,DIRECTORY+32768,32)
             if disk[i:i+12]==b'\0GAP     BIN')
    disk[gap+16:gap+18]=bytes(2)
    return bytes(disk)


def exercise(term, args):
    rc, k = args.rom, args.tpa
    prompt = r'\rA[0-9]+[^\r\n]*>  \rA[0-9]+[^\r\n]*> '
    if rc:
        term.expect(r'Boot \[H=Help\]:',60)
        time.sleep(.45)
        os.write(term.master,b'2')
        time.sleep(.25)
        os.write(term.master,b'\r')
        if args.dual:
            term.expect('Enter = auto',30)
            os.write(term.master,b'6' if k==62 else b'\r')
    term.expect('Enter: boot',40)
    os.write(term.master,b'\r')
    term.expect('A0:INFO',60)
    term.expect(prompt,30)

    def run(line, marker=''):
        start = len(term.data)
        term.type_command(line)
        if line.startswith('peek '):
            term.expect('quit')
            os.write(term.master,bytes([3]))
        term.expect(prompt,60)
        body = term.data[start:].decode('latin1').replace('\r\r\n','\r\n').split('\r\n',1)[-1]
        print(line,repr(body[:95]),flush=True)
        check(marker in body, line+' expected '+marker)
        return body

    full = "max62" if args.dual and k==62 else "big"
    big = 'PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed'
    if rc and args.mms:
        run('assign m:=md0:', 'MD0')
        run('assign m:=')
        run('mmsinit','MMS active')
    run('ver /v','BetterCP/M Banked 1.3.1')
    run('get note.txt','LOADED')
    run('ver /v','BetterCP/M Banked 1.3.1')
    run('get note.txt','LOADED')
    run('peek 100 10f','|Ordinary documen|')
    run('get 180 pair.bin','LOADED')
    run('observe','Application bytes OK')
    run('get 1d80 note.txt','LOADED')
    run('get 1d81 note.txt','FILE WILL NOT FIT')
    run('get 1d81 pair.bin','FILE WILL NOT FIT')
    run('get 00ff note.txt','PROTECTED MEMORY')
    run('get fff0 note.txt','FILE WILL NOT FIT')
    run('get 6000 note.txt','FILE WILL NOT FIT')
    run('get absent.bin','NO FILE')
    run('peek 1d80 1d8f','|Ordinary documen|')
    run('get gap.bin','READ ERROR')
    run('ver /v','BetterCP/M Banked 1.3.1')
    run('get pair.bin','LOADED')
    run('poke 100 41 42')
    run('save 1 saved.bin')
    run('save 255 saved.bin','SAVE pages filename')
    run('get 180 saved.bin','LOADED')
    run('peek 180 183','41 42 02 03')
    run('peek 200 203','80 81 82 83')
    run('get note.txt','LOADED')
    run(full,big)
    run('ver /v','BetterCP/M Banked 1.3.1')
    print('PASS',args.image.name,k,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path)
    parser.add_argument('simulator',type=Path)
    parser.add_argument('--rom',type=Path)
    parser.add_argument('--dual',action='store_true')
    parser.add_argument('--mms',action='store_true',help='Activate MMS on a fresh emulated MD0')
    parser.add_argument('--tpa',type=int,choices=(62,63),default=63)
    args=parser.parse_args()
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        raw=prepare(work,args.image)
        sim=args.simulator.resolve()
        cmd=[str(sim)]
        if args.rom:
            (work/'session.ide').write_bytes(ide_header(raw)+raw)
            cmd+=['-b','-a','-f','-r',str(args.rom.resolve()),'-i','session.ide']
        else:
            (work/'disks/images').mkdir(parents=True)
            (work/'disks/drivea.dsk').write_bytes(raw)
        term=Terminal(sim,work,command=cmd)
        try:
            exercise(term,args)
        finally:
            term.close()


if __name__=='__main__':
    main()
