"""Check normal command resolution with a disposable A0 CCP.COM on cpmsim."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from check_banked_cpx import DISKDEFS, Terminal


def verify(image, sim):
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w/'disks/images').mkdir(parents=True)
        (w/'disks/drivea.dsk').write_bytes(image.read_bytes())
        (w/'diskdefs').write_text(DISKDEFS)
        # Print a unique marker using BDOS 9 and return through warm boot.
        (w/'CCP.COM').write_bytes(bytes.fromhex('110b010e09cd0500c30000') + b'EXTERNAL CCP COMMAND$')
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disks/drivea.dsk',
                        'CCP.COM','0:CCP.COM'],cwd=w,check=True)
        term = Terminal(sim,w,command=[str(sim)])
        prompt = r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            term.expect(prompt,30)
            for line, expected in [('var keep=Good',''),('ccp mini','EXTERNAL CCP COMMAND'),
                                   ('ccp default','EXTERNAL CCP COMMAND'),('echo %KEEP%','Good')]:
                start = term.cursor
                term.type_command(line)
                term.expect(prompt,30)
                reply = term.data[start:term.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
                assert reply == expected, (line,reply)
                print(line,repr(reply))
        finally:
            term.close()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    verify(*(Path(x).resolve() for x in sys.argv[1:]))
