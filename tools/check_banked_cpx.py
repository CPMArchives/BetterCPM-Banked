"""Exercise disposable Banked media. Use --rom for a raw RomWBW boot image."""
import argparse
from binascii import crc_hqx
from pathlib import Path
import os
import re
import struct
import subprocess
import time
from tempfile import TemporaryDirectory

from build_cpx_module import make_module
from check_banked_calls import assemble, check
from check_banked_hbios_62k import ide_header
from romwbw_media import DIRECTORY, DISKDEFS, SIZE
from test_romwbw_system import Terminal


def fixture(work, name, number, fail=False):
    """Public BCPX2 with observable initialization, dispatch and shutdown."""
    match = ''.join(f"""        LD A,(DE)
        CP '{letter}'
        JR NZ,MISS
        INC DE
""" for letter in name)
    code, labels = assemble(work, 'z80asm', name, f"""        ASEG
        ORG 08000H
        DS 8,0
        LD A,B
        CP {len(name)}
        JR NZ,MISS
{match}        LD E,'@'
        LD C,2
        CALL 5
        SCF
        RET
MISS:   OR A
        RET
INIT:   LD E,'{number}'
        LD C,2
        CALL 5
        LD A,{int(fail)}
        RET
STOP:   LD E,'{chr(96+number)}'
        LD C,2
        JP 5
        END
""", 0x8000)
    raw = bytearray(make_module(name=name, version=(1,0), commands=[name],
                    linked_base=0x8000, code=code, relocations=[],
                    init_offset=labels['INIT']-0x8000, shutdown_offset=labels['STOP']-0x8000))
    raw[4] = 2
    raw.extend(b'BP\2\0'+bytes(16))
    return raw+struct.pack('<H',crc_hqx(raw,65535))


def prepare(work, image, hide):
    with image.open('rb') as stream:
        (work/'boot.img').write_bytes(stream.read(SIZE))
    (work/'diskdefs').write_text(DISKDEFS)

    def cpm(tool, *args):
        subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw','boot.img',*args],
                       cwd=work,check=True)

    def put(name, data):
        (work/name).write_bytes(data)
        cpm('cpmcp',name,'0:'+name)

    for i, name in enumerate(('ALFA','BETA','GAMA','FAIL','EXTRA'),1):
        put(name+'.CPX',fixture(work,name,i,name=='FAIL'))
    bad = fixture(work,'BAD',6)
    bad[-1] ^= 1
    put('BAD.CPX',bad)
    # Give each negative case a good CRC to isolate rejection of the
    # binding, relocation offset and oversized allocation respectively.
    for name in ('FOREIGN','BADREL','HUGE'):
        raw = fixture(work,name,7)[:-2]
        if name=='FOREIGN':
            raw[-17:] = b'\1'+b'X'*16
        elif name=='BADREL':
            struct.pack_into('<H',raw,22,1)
            struct.pack_into('<H',raw,48,65535)
        else:
            struct.pack_into('<H',raw,14,0x7000)
        put(name+'.CPX',raw+struct.pack('<H',crc_hqx(raw,65535)))
    put('INPUT.COM',assemble(work,'z80asm','input',"""        ASEG
        ORG 0100H
        LD DE,READY
        LD C,9
        CALL 5
        LD DE,LINE
        LD C,10
        CALL 5
        LD A,(LINE+1)
        CP 240
        JP NZ,0
        LD DE,OK
        LD C,9
        CALL 5
        JP 0
READY:  DB 'INPUT>$'
OK:     DB 'LINE OK$'
LINE:   DB 255
        DS 256,0
        END
""",256)[0])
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
    if hide:
        for command in ('dir','type','ren','era'):
            cpm('cpmrm','0:'+command+'.com')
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

    def run(line, marker='', answer=None):
        start = len(term.data)
        term.type_command(line)
        if line.startswith('peek '):
            term.expect('quit')
            os.write(term.master,bytes([3]))
        if answer:
            term.expect(r'LAST\.TXT - Erase\? Y/N')
            os.write(term.master,answer)
        if line=='input':
            term.expect('INPUT>')
            for _ in range(240):
                os.write(term.master,b'x')
                term.expect('x')
            os.write(term.master,b'\r')
        term.expect(prompt,60)
        body = term.data[start:].decode('latin1').replace('\r\r\n','\r\n').split('\r\n',1)[-1]
        print(line,repr(body[:95]),flush=True)
        check(marker in body, line+' expected '+marker)
        return body

    def inventory(*names):
        body = run('cpx list',f'TPA available: {k}K')
        check(re.findall(r'([A-Z]+)\.CPX',body)==list(names),'order '+body)

    full, over = ('max62','over62') if args.dual and k==62 else ('big','over')
    big = 'PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed'
    inventory('RCP')
    if rc and args.mms:
        run('assign m:=md0:', 'MD0')
        run('assign m:=')
        run('mmsinit','MMS active')
        inventory('RCP')
    run('dir /ver','Resident RCP')
    if not args.hide:
        for prefix in (':','.'):
            check('Resident RCP' not in run(prefix+'dir /ver','Directory Listing'),'override')
    run('copy one.txt=banked.txt')
    run('type one.txt','CONFIG /SHOW')
    run('ren two.txt=one.txt')
    run('move last.txt=two.txt')
    run('type last.txt','CONFIG /SHOW')
    run('era last.txt',answer=b'N')
    run('type last.txt','CONFIG /SHOW')
    run('era last.txt',answer=b'Y')
    run('dir last.txt','NO FILE')
    run('user 1','A1')
    run('user 0','A0')
    run('ver','BetterCP/M Banked')
    run('cls','\x1b[2J')
    run('cpx load alfa')
    run('alfa','1@')
    check('1@' not in run('alfa','@'),'cache reinitialized')
    run(full,big)
    run('alfa','1@')
    run('dir /ver','Resident RCP')
    run('ver /v','BetterCP/M Banked')
    run('get note.txt','LOADED')
    run('ver /v','BetterCP/M Banked')
    inventory('RCP','ALFA')
    run('alfa','1@')
    check('a' in run('get note.txt','LOADED'),'monitor shutdown')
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
    run('ver /v','BetterCP/M Banked')
    run('get pair.bin','LOADED')
    run('poke 100 41 42')
    run('save 1 saved.bin')
    run('save 255 saved.bin','SAVE pages filename')
    run('get 180 saved.bin','LOADED')
    run('peek 180 183','41 42 02 03')
    run('peek 200 203','80 81 82 83')
    run('get note.txt','LOADED')
    run(full,big)
    inventory('RCP','ALFA')
    run('alfa','1@')
    run('input','LINE OK')
    inventory('RCP','ALFA')
    for name in ('bad','missing','foreign','badrel','huge'):
        run('cpx load '+name,'CPX unavailable')
    inventory('RCP','ALFA')
    run('cpx load beta.cpx')
    run('beta','12@')
    check('ba' in run(full,big),'reverse shutdown before transient')
    run('alfa','12@')
    run('cpx load fail')
    run('alfa','124ba')
    run('cpx unload fail')
    run('cpx load gama')
    run('cpx load beta')
    run('cpx load extra','CPX profile error')
    inventory('RCP','ALFA','BETA','GAMA')
    run('gama','123@')
    run('poke '+('8000' if rc else '9000')+' 22','cba')
    run('beta','123@')
    run('cpx unload beta')
    inventory('RCP','ALFA','GAMA')
    run('cpx unload gama')
    run('cpx unload alfa')
    run('cpx unload alfa')
    inventory('RCP')
    run(full,big)
    run('dir /ver','Resident RCP')
    check('@' not in run('alfa','?'),'removed extension executed')
    run(over,'FILE WILL NOT FIT')
    run('rsx list','NDR')
    run('cpx unload rcp')
    inventory()
    run('cpx load rcp')
    run('dir /ver','Resident RCP')
    print('PASS',args.image.name,k,'RomWBW' if rc else 'cpmsim',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path)
    parser.add_argument('simulator',type=Path)
    parser.add_argument('--rom',type=Path)
    parser.add_argument('--dual',action='store_true')
    parser.add_argument('--hide',action='store_true')
    parser.add_argument('--mms',action='store_true',help='Activate MMS on a fresh emulated MD0')
    parser.add_argument('--tpa',type=int,choices=(62,63),default=63)
    args=parser.parse_args()
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        raw=prepare(work,args.image,args.hide)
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
