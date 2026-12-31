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
        counter=w/'load.log'
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            t.expect(r'Boot \[H=Help\]:',180)
            time.sleep(.5)
            os.write(t.master,b'2')
            time.sleep(.3)
            os.write(t.master,b'\r')
            t.expect(prompt,700)
            for j in range(28):
                t.type_command("var k%02d=V"%j);t.expect(prompt,90)
            t.type_command("echo %k27%");t.expect("V",90);t.expect(prompt,90)
            for mode,period in ((0,61440),(1,73720)):
                for phase in (0,12000,36000,60000):
                    n=counter.stat().st_size
                    (w/'arm').write_text(f'{mode} {period} {phase}')
                    t.type_command('var a='+'x'*70)
                    t.expect(prompt,90)
                    if mode:
                        for command in ('echo %A%','var b=Two','echo %B%','echo %A%')*2:
                            t.type_command(command)
                            t.expect(prompt,90)
                    deadline=time.monotonic()+60
                    while time.monotonic()<deadline:
                        chunk=counter.read_text()[n:]
                        if 'END ' in chunk: break
                        time.sleep(.02)
                    print(chunk,end='',flush=True)
                    assert 'END ' in chunk
                    if not mode:
                        os.write(t.master,b'\x18')
                        m=t.expect(r'\rA0 \[ROOT\]> [A-Za-z]+\rA0 \[ROOT\]> +\rA0 \[ROOT\]> ',60)
                        print('EDITOR',m.split('> ')[1].split('\r')[0])
                    t.type_command('echo %A%')
                    t.expect('x'*70,90)
                    t.expect(prompt,90)
                    print('RECOVERED')
        finally: t.close()
if __name__=='__main__':
    measure(*(Path(x).resolve() for x in sys.argv[1:]))
