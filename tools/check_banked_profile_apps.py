"""Exercise the public BIOS vector and SDK provider on disposable 1.1 images."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_banked_calls import assemble
from check_banked_linear import session
from check_banked_tpa import HIGH, LOW, BIG, OVER
from check_banked_usb import boot, SIZE
from romwbw_media import DISKDEFS

ROOT = Path(__file__).resolve().parents[1]

# Base of the public jump table is WBOOT minus three bytes.
PROBE = """
        ASEG
        ORG 100H
        LD HL,(1)
        LD DE,24
        ADD HL,DE
        LD BC,0
        LD E,0
        CALL VECTOR
        LD A,H
        OR L
        JR Z,BAD
        LD DE,10
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        LD A,D
        OR E
        JR Z,BAD
        LD A,(DE)
        LD B,A
        INC DE
        LD A,(DE)
        OR B
        JR Z,BAD
        LD DE,OK
        JR PRINT
BAD:    LD DE,ERR
PRINT:  LD C,9
        CALL 5
        JP 0
VECTOR: JP (HL)
OK:     DB 'BIOS SELDSK and DPB passed',13,10,'$'
ERR:    DB 'BIOS probe failed',13,10,'$'
        END
"""


def prepare(w, source, rom):
    sdk = ROOT/'sdk/banked'
    subprocess.run(['z80asm','-fb','-ocounter.bin',sdk/'counter.mac'],cwd=w,check=True)
    subprocess.run([sys.executable,'-B',sdk/'leaf.py','pack','COUNTER','TICK',
                    'counter.bin','counter.rsx','--fixup','1'],cwd=w,check=True)
    (w/'probe.com').write_bytes(assemble(w,shutil.which('z80asm'),'probe',PROBE,256)[0])
    (w/'diskdefs').write_text(DISKDEFS)
    with source.open('rb') as f:
        f.seek(1024 if rom else 0)
        (w/'boot.img').write_bytes(f.read(SIZE))
    for name in ('counter.rsx','probe.com'):
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',
                        'boot.img',name,'0:'+name],cwd=w,check=True)
    if rom:
        shutil.copyfile(source,w/'session.ide')
        with (w/'session.ide').open('r+b') as f:
            f.seek(1024)
            f.write((w/'boot.img').read_bytes())
    else:
        (w/'disks/images').mkdir(parents=True)
        (w/'boot.img').rename(w/'disks/drivea.dsk')


def exercise(w,lab,k,rom):
    prepare(w,lab/'Banked-USB.ide' if rom else lab/'factory'/str(k)/'drivea.dsk',rom)
    maximum = BIG if k==63 else ('max62' if rom else 'big','62 KiB COM passed')
    commands = [('probe','BIOS SELDSK and DPB passed'),('rsx load counter','RSX updated'),
                ('rsx list','TICK 1[.]0'), ('ver /v',f'TPA available: {k}K'),
                maximum, ('rsx list','TICK 1[.]0'), ('rsx unload tick','RSX updated'),
                ('rsx list',f'TPA available: {k}K'),('cpx list',f'TPA available: {k}K'),
                ('config /show','HD512'),
                maximum,
                OVER if k==63 or not rom else ('over62',OVER[1])]
    if rom:
        shutil.copyfile(lab/'Banked-USB.img',w/'usb.img')
        boot(w,lab,w/'usb.img',commands,selector=HIGH if k==63 else LOW,timeout=220)
    else:
        session(lab/'runtime/cpmsim/cpmsim',w,commands)
    print('PASS',k,'KiB','RomWBW' if rom else 'cpmsim','BIOS, maximum COM with TICK loaded, RSX, CPX, CONFIG, COM limits')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('platform',choices=('cpmsim','romwbw'))
    p.add_argument('lab',type=Path)
    args = p.parse_args()
    for k in (63,62):
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp),args.lab.resolve(),k,args.platform=='romwbw')
