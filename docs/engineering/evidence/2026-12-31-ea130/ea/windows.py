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
            (w/"ea-ready").touch()
            for c in ('rem test','echo latency','var a=One','echo %A%','var b='+'v'*40,'echo %B%','var c='+'x'*70,'echo %C%','var a=Two','echo %A%', 'echo Mixed%a%Case', 'echo %missing%', 'echo %C%%C%', 'var keep=SpElLiNg', 'echo %KEEP%', 'echo recalled','recall'):
                n=len(counter.read_text().splitlines())
                start=t.cursor
                if c=='recall':
                    os.write(t.master,b'\x0b')
                    t.expect(r'\rA0 \[ROOT\]> echo recalled *\rA0 \[ROOT\]> echo recalled',60)
                    os.write(t.master,b'\r')
                else:
                    t.type_command(c)
                t.expect(prompt,180)
                lines=counter.read_text().splitlines()[n:]
                reply=t.data[start:t.cursor].decode('latin1').split('\n',1)[-1].split('\r')[0]
                print(c,lines,repr(reply),flush=True)
                assert any(s.startswith('G ') for s in lines)
                assert len([s for s in lines if s.startswith('D ')])==1
        finally: t.close()
if __name__=='__main__':
    measure(*(Path(x).resolve() for x in sys.argv[1:]))
