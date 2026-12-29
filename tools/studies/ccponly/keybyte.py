"""Measure byte 0Ah at the editor's input API independently of the CCP."""
import json
import os
from pathlib import Path
import subprocess
import sys
import termios
from tempfile import TemporaryDirectory
import time

from check_banked_cpx import DISKDEFS, SIZE, Terminal, ide_header
from split_results import digest, media

# A transient emits !, polls BDOS 6 with E=FFh exactly as the editor does,
# then prints the byte plus 40h and returns. J means 0Ah and M means 0Dh.
PROGRAM = bytes.fromhex('1e21 0e02 cd0500 1eff 0e06 cd0500 b7 28f6 c640 5f 0e02 cd0500 c9')

def run(mode, root, lab):
    assert mode in ('rp','cp')
    source = media(root,mode)
    with TemporaryDirectory() as td:
        w = Path(td)
        (w/'diskdefs').write_text(DISKDEFS)
        (w/'KEYBYTE.COM').write_bytes(PROGRAM)
        with source.open('rb') as f:
            (w/'b').write_bytes(f.read(SIZE))
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b','KEYBYTE.COM','0:KEYBYTE.COM'],
                       cwd=w,check=True)
        rc = mode == 'rp'
        if rc:
            raw = (w/'b').read_bytes()
            (w/'s.ide').write_bytes(ide_header(raw)+raw)
            sim=lab/'RC2014/rc2014-usb'
            cmd=[str(sim),'-b','-a','-f','-r',str(lab/'RC2014/RCZ80_std.rom'),'-i','s.ide']
        else:
            (w/'disks/images').mkdir(parents=True)
            (w/'b').rename(w/'disks/drivea.dsk')
            sim=lab/'Banked-linear/cpmsim'
            cmd=[str(sim)]
        t=Terminal(sim,w,command=cmd)
        try:
            if rc:
                t.expect(r'Boot \[H=Help\]:',120)
                time.sleep(.45)
                os.write(t.master,b'2')
                time.sleep(.25)
                os.write(t.master,b'\r')
                t.expect('Enter = auto',120)
                os.write(t.master,b'\r')
            t.expect('Enter: boot',120)
            os.write(t.master,b'\r')
            t.expect('A0:INFO',720)
            prompt=r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
            t.expect(prompt,180)
            results=[]
            for raw_input in (False,True):
                attrs=termios.tcgetattr(t.master)
                attrs[0] &= ~(termios.IXON | termios.IXOFF)
                attrs[3] &= ~termios.IEXTEN
                if raw_input:
                    attrs[0] &= ~(termios.INLCR | termios.ICRNL | termios.IGNCR)
                termios.tcsetattr(t.master,termios.TCSANOW,attrs)
                t.type_command('keybyte')
                t.expect('!',240)
                os.write(t.master,b'\x0a')
                reply=t.expect('[JM]',90)
                results.append(ord(reply)-64)
                print(mode,raw_input,results[-1],flush=True)
                t.expect(prompt,240)
            return dict(source=digest(source),sent=10,received=results)
        finally:
            t.close()

if __name__=='__main__':
    mode,root,lab,out=sys.argv[1:]
    Path(out).write_text(json.dumps(run(mode,Path(root),Path(lab).resolve()))+'\n')
