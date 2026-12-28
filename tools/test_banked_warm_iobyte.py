"""Exercise Banked warm returns on a private cpmsim HD512 or RomWBW USB copy.

Supply simulator and image. For RCZ80_std also supply --rom and --tpa.
Requires z80asm and cpmtools. Never pass a device as the image.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from test_romwbw_system import Terminal


def probe_source(lines):
    source = ['ASEG', 'ORG 100H', 'LD SP,5000H', *lines, 'END']
    return ''.join(('' if ':' in line else '        ')+line+'\n' for line in source)


def install(work, image, name, lines):
    (work/'probe.mac').write_text(probe_source(lines))
    subprocess.run(['z80asm', '-fb', '-oprobe.com', 'probe.mac'], cwd=work, check=True)
    subprocess.run(['cpmcp', '-T', 'raw', '-f', 'hd512', image, 'probe.com',
                    '0:' + name + '.COM'], cwd=work, check=True)


def prepare(work, image):
    (work/'diskdefs').write_text(
        'diskdef hd512\n seclen 512\n tracks 1040\n sectrk 16\n'
        ' blocksize 4096\n maxdir 512\n skew 0\n boottrk 16\n os 2.2\nend\n')
    for name, lines in probes():
        install(work, image, name, lines)


def probes():
    # Make the private copy silent through a real BIOS character call.
    start = ['LD DE,TEXT', 'LD C,9', 'CALL 5', 'LD A,(3)', 'PUSH AF',
             'OR 3', 'LD (3),A', 'LD HL,(1)', 'LD DE,9', 'ADD HL,DE',
             'LD C,10', 'CALL OUTPUT', 'POP AF']
    end = ['JP 0', 'OUTPUT: JP (HL)', "TEXT: DB 'VISIBLE$'"]
    for name, action in {
        'DIRECT': ['LD (3),A'],
        'ZERO': ['LD (3),A', 'LD C,0', 'CALL 5'],
        'SETIO': ['LD E,A', 'LD C,8', 'CALL 5'],
        'SELECTX': ['LD A,0BDH', 'LD (3),A'],
        'SILENT': [],
    }.items():
        yield name, start + action + end
    # Verify the next application's inherited non-console bits. A constant
    # reset to the cold IOBYTE would pass a prompt-only test.
    yield 'OBSERVE', ['LD A,(3)', 'CP 0BDH', 'LD DE,BAD',
            'JR NZ,SHOW', 'LD DE,GOOD', 'SHOW: LD C,9', 'CALL 5', 'JP 0',
            "BAD: DB 'WRONG BYTE$'", "GOOD: DB 'BYTE BD$'"]


def run(sim, image, rom, tpa):
    if not image.is_file():
        raise ValueError('Expected an ordinary disk image file')
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        disks = work/'disks'
        (disks/'images').mkdir(parents=True)
        boot = disks/'drivea.dsk'
        size = 1040 * 16 * 512
        with image.open('rb') as src:
            src.seek(1024 if rom else 0)
            data = src.read(size)
        if len(data) != size:
            raise ValueError('Incomplete HD512 image')
        boot.write_bytes(data)
        prepare(work, boot)
        cmd = [str(sim)]
        if rom:
            ide = work/'test.ide'
            shutil.copyfile(image, ide)
            with ide.open('r+b') as dst:
                dst.seek(1024)
                dst.write(boot.read_bytes())
            cmd += ['-b', '-a', '-f', '-r', str(rom), '-i', str(ide)]
        term = Terminal(sim, work, command=cmd)
        prompt = r'ROOT\]>  \rA0 \[ROOT\]> '
        try:
            if rom:
                term.expect('Boot .*Help.*:', 60)
                time.sleep(.45)
                os.write(term.master, b'2')
                time.sleep(.2)
                os.write(term.master, b'\r')
                term.expect('Enter = auto', 60)
                os.write(term.master, b'6' if tpa == 62 else b'\r')
                term.expect(f'{tpa}K /', 30)
            term.expect(prompt, 240 if rom else 60)
            for name in ['DIRECT', 'ZERO', 'SETIO', 'SELECTX', 'OBSERVE',
                         'SILENT', 'OBSERVE']:
                term.type_command(name)
                term.expect('BYTE BD' if name == 'OBSERVE' else 'VISIBLE', 30)
                term.expect(prompt, 30)
                print(name, 'PASS', flush=True)
        finally:
            term.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('sim', 'image', '--rom'):
        parser.add_argument(arg, type=lambda p: Path(p).resolve())
    parser.add_argument('--tpa', type=int, choices=(62, 63), default=63)
    run(**vars(parser.parse_args()))
