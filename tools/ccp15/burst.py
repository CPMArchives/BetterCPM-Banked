"""Check Terminal.type_command with unpaced Backspace on RC2014 on disposable single-profile 63K media."""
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
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            t.expect(r'Boot \[H=Help\]:',180)
            time.sleep(.5)
            os.write(t.master,b'2')
            time.sleep(.3)
            os.write(t.master,b'\r')
            t.expect(prompt,700)
            rows=[]
            for _ in range(3):
                start=t.cursor
                t.type_command('echo casX\x08e')
                t.expect(prompt,90)
                reply=t.data[start:t.cursor].decode('latin1').split('\n',1)[1].split('\r')[0]
                rows.append(reply)
            return rows
        finally:
            t.close()
if __name__=='__main__':
    sim,rom,media=map(lambda a:Path(a).resolve(),sys.argv[1:])
    print(json.dumps(measure(sim,rom,media),indent=2))
