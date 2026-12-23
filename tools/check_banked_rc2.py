"""Exercise RC2 launcher and guest changes using only disposable working disks."""
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from check_banked_candidate import Terminal, PROMPT, check


def trial(folder, profile, mode, steps):
    args = ['sh', 'Start.command', profile, *mode]
    t = Terminal(folder/'Start.command', folder, command=args)
    try:
        t.expect(PROMPT, 120)
        check(b'Boot drive: A:' in t.data, 'boot message')
        for line, expected in steps:
            start = len(t.data)
            t.type_command(line)
            if line.startswith('help '):
                t.expect('Choice', 10)
                os.write(t.master, b'Q')
            if line.startswith('era '):
                t.expect('Erase', 10)
                os.write(t.master, b'Y')
            t.expect(PROMPT, 12)
            reply = t.data[start:t.cursor].decode('latin1')
            print(profile, line, flush=True)
            check(re.search(expected, reply), reply[-650:])
        t.type_command('exit')
        t.expect('System halted')
        t.process.wait(timeout=10)
    finally:
        t.close()


def exercise(folder, profile):
    image = folder/'state'/profile/'disks/images/WORK.DSK'
    trial(folder, profile, ['--create','WORK.DSK'], [
        ('dir b:', 'NO DISK MOUNTED'),
        ('config /set p off','Drive changed'),
        ('dir p:', 'INVALID DRIVE'),
        ('mount   b:   work.dsk', 'mounted read/write'),
        ('config /show', r'WORK\.DSK +R/W'),
        ('pip b:=a:banked.txt', ''),
        ('ren b:test.txt=b:banked.txt','1 FILE RENAMED'),
        ('ren b:test.txt b:two.txt','1 FILE RENAMED'),
        ('ren b:three.txt=two.txt','1 FILE RENAMED'),
        ('ren a:wrong.txt=b:three.txt','Invalid filespec'),
        ('ren b:wrong.txt=b1:three.txt','Invalid filespec'),
        ('ren test.txt=b:three.txt','1 FILE RENAMED'),
        ('type b:test.txt','BetterCP/M Banked'),
        ('mount b:   /u', 'Image offline'),
        ('dir b:', 'NO DISK MOUNTED'),
        ('mount b: work.dsk   /ro', 'mounted read-only'),
        ('config /show', r'WORK\.DSK +R/O'),
        ('help mount',r'MOUNT B: ARCHIVE.DSK /RO\s*\n\s*DIR B:'),
        ('help dup',r'--create WORK.DSK'),
    ])
    data = image.read_bytes()
    check(len(data)==256256, 'IBM3740 image size')
    for options in (['--create','WORK.DSK'],['--write','../WORK.DSK'],['--write','MISSING.DSK']):
        result = subprocess.run(['sh','Start.command',profile,*options],cwd=folder,
                                capture_output=True,timeout=10)
        check(result.returncode and image.read_bytes()==data,'unsafe image argument')
    trial(folder, profile, [], [('mount b: work.dsk','mounted read-only'),
                                ('type b:test.txt','BetterCP/M Banked')])
    trial(folder, profile, ['--write','WORK.DSK'], [
        ('mount b: work.dsk','mounted read/write'),
        ('era b:test.txt','1 FILE ERASED'),
        ('dir b:', '241K FREE'),
        ('pip b:one.txt=a:banked.txt',''),
        ('pip b:two.txt=a:banked.txt',''),
        ('ren b:*.bak=b:*.txt','2 FILES RENAMED')])
    print('PASS',profile,'KiB RC2',flush=True)


if __name__ == '__main__':
    archive, = Path(sys.argv[1]).resolve().glob('*-cpmsim.zip')
    with TemporaryDirectory() as temp:
        subprocess.run(['unzip','-q',archive,'-d',temp],check=True)
        for n in ['63','62']:
            exercise(Path(temp)/archive.stem,n)
