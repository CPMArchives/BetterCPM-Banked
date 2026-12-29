"""Run one cpmsim check with private AUX pipes on a disposable simulator copy."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

if not __debug__:
    raise SystemExit('Enable assertions')
script, *args = sys.argv[1:]
assert script in ('product.py', 'run.py') and args[0]=='cpmsim'
work = Path('runs')/'-'.join(args)
assert not work.exists()
original = Path(os.environ['DRIVER_LAB'])/'Banked-linear/cpmsim'
with tempfile.TemporaryDirectory(prefix='x',dir='/tmp') as lab:
    target = Path(lab)/'Banked-linear/cpmsim'
    target.parent.mkdir()
    image = original.read_bytes()
    for name in ('auxin','auxout'):
        old = ('/tmp/.z80pack/cpmsim.'+name).encode()
        pipe = Path(lab)/name
        new = os.fsencode(pipe)
        assert len(new)<=len(old) and image.count(old)==1
        image = image.replace(old,new.ljust(len(old),b'\0'))
        os.mkfifo(pipe)
    target.write_bytes(image)
    target.chmod(0o700)
    if sys.platform=='darwin':
        subprocess.run(['codesign','-f','-s','-',target],check=True,capture_output=True)
    reader = None
    try:
        with subprocess.Popen([sys.executable,'-Bu',script,*args],
                              env=dict(os.environ,DRIVER_LAB=lab)) as test:
            while not work.is_dir() and test.poll() is None:
                time.sleep(.02)
            if work.is_dir():
                with (work/'auxiliaryout.txt').open('xb') as output:
                    reader = subprocess.Popen(['cat',Path(lab)/'auxout'],stdout=output)
            sys.exit(test.wait())
    finally:
        if reader is not None:
            reader.terminate()
            reader.wait()
