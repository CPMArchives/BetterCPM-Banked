"""Smoke-test a packaged factory or standalone image on a private copy."""
import os
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from check_banked_cpx import Terminal, SIZE, ide_header


def boot(archive, lab, choice):
    rc = 'Standalone' in archive.name
    assert choice in (('62','63') if rc else ('62','63','mms'))
    name = 'Banked-Boot.img' if rc else f'factory/{choice}/drivea.dsk'
    with ZipFile(archive) as z:
        image = z.read(archive.stem+'/'+name)
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        if rc:
            assert len(image) == 16*SIZE
            (w/'boot.ide').write_bytes(ide_header(image[:SIZE],16)+image)
            sim = lab/'RC2014/rc2014-usb'
            cmd = [str(sim),'-b','-8','-c','-R','-f','-r',str(sim.with_name('RCZ80_std.rom')),'-i','boot.ide']
        else:
            (w/'disks/images').mkdir(parents=True)
            (w/'disks/drivea.dsk').write_bytes(image)
            sim = lab/'Banked-linear/cpmsim'
            cmd = [str(sim)]
        t = Terminal(sim,w,command=cmd)
        prompt = r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            if rc:
                t.expect(r'Boot \[H=Help\]:',240)
                time.sleep(.5)
                os.write(t.master,b'2')
                time.sleep(.3)
                os.write(t.master,b'\r')
                t.expect('Enter = auto',600)
                os.write(t.master,b'6' if choice=='62' else b'\r')
                t.expect('62K / manual' if choice=='62' else '63K / qualified RCZ80',300)
            t.expect(prompt,700 if rc else 30)
            for command,expected in [('ver','1.5.1'),('ver /v','1.5.1'),('cpx list','RCP.CPX'),
                                     ('ccp mini','?'),('ccp default','?'),
                                     ('echo ready','ready')]:
                start = t.cursor
                t.type_command(command)
                t.expect(prompt,240 if rc else 30)
                reply = t.data[start:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
                print(command,repr(reply[:140]),flush=True)
                assert expected in reply
                if expected == '?':
                    assert reply == '?'
                if command == 'cpx list':
                    assert ('62K' if choice=='62' else '63K') in reply
            assert b'BAD INT' not in bytes(t.data).upper()
            print('PASS',archive.name,choice)
        finally:
            t.close()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    boot(Path(sys.argv[1]),Path(sys.argv[2]).resolve(),sys.argv[3])
