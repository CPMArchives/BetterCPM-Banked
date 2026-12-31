"""Paired RC2014 samples on disposable single-profile 63K media."""
from pathlib import Path
from tempfile import TemporaryDirectory
from check_banked_cpx import Terminal,ide_header
import os,sys,time,json
def measure(sim,rom,image):
    with TemporaryDirectory() as td:
        w=Path(td)
        data=image.read_bytes()
        (w/'session.ide').write_bytes(ide_header(data)+data)
        t=Terminal(sim,w,command=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom),'-i','session.ide'])
        counter=w/'counter.log'
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            t.expect(r'Boot \[H=Help\]:',180)
            time.sleep(.5)
            os.write(t.master,b'2')
            time.sleep(.3)
            os.write(t.master,b'\r')
            t.expect(prompt,700)
            rows={}
            for c in ('rem test','echo latency','var a=One','echo %A%'):
                n=len(counter.read_text().splitlines())
                t.type_command(c)
                t.expect(prompt,180)
                lines=counter.read_text().splitlines()
                assert len(lines)==n+1,(c,lines)
                rows[c]=list(map(int,lines[-1].split()))
            return rows
        finally:
            t.close()
if __name__=='__main__':
    sim,rom,media=map(lambda a:Path(a).resolve(),sys.argv[1:])
    print(json.dumps(measure(sim,rom,media),indent=2))
