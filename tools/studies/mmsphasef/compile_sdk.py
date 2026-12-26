"""Build both SDK examples and the native C test on a disposable cpmsim drive.

Arguments are the CP/M compiler directory, cpmsim executable, enabled drivea.dsk
and new output directory. Supply unpacked HI-TECH C 3.09 (lowercase filenames).
"""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from test_romwbw_system import Terminal
from romwbw_media import DISKDEFS

sdk=HERE.parents[2]/'sdk/banked/mms'


def build(compiler, simulator, drive, out):
    out.mkdir()
    subprocess.run([sys.executable, sdk/'generate.py', '--check'], check=True)
    subprocess.run(['z80asm','-fb','-o'+str(out/'map.com'),'map.mac'],cwd=sdk,check=True)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        (work/'disks/images').mkdir(parents=True)
        disk=work/'disks/drivea.dsk'
        shutil.copyfile(drive,disk)
        (work/'diskdefs').write_text(DISKDEFS)

        def copy(src,dest):
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',disk,src,dest],
                           cwd=work,check=True)

        for name in ('cpp.com','p1.com','cgen.com','zas.com','linq.com','libc.lib',
                     'crtcpm.obj','limits.h','stdio.h','stdarg.h','stddef.h'):
            copy(compiler/name,'0:'+name)
        for source in sdk.iterdir():
            if source.suffix in ('.as','.h','.c'):
                local=work/source.name
                local.write_bytes(source.read_text().replace('\n','\r\n').encode('ascii')+b'\x1a')
                copy(local,'0:'+local.name)
        terminal=Terminal(simulator,work,command=[str(simulator)])
        prompt=r'ROOT\]> _ \rA0 \[ROOT\]> '

        def execute(line, expect=None):
            start=len(terminal.data)
            terminal.type_command(line)
            terminal.expect(prompt,60)
            result=bytes(terminal.data[start:]).replace(b'\r',b'').split(b'\n',1)[-1].split(b'A0 [ROOT]>')[0]
            if expect:
                if expect not in result:
                    raise RuntimeError((line,result))
            elif any(row.strip() and b'(warning)' not in row and row.strip()!=b'EXAMPLE.C:'
                     for row in result.splitlines()):
                raise RuntimeError((line,result))

        try:
            terminal.expect(prompt,30)
            execute('zas -ohtmms.obj htmms.as')
            execute('zas -ovisit.obj visit.as')
            for stem in ('example','sdkcheck'):
                execute(f'cpp -DCPM -Ia: -Dz80 -DHI_TECH_C {stem}.c {stem}.i')
                execute(f'p1 {stem}.i {stem}.p')
                execute(f'cgen {stem}.p {stem}.as')
                execute(f'zas -o{stem}.obj {stem}.as')
                extra='visit.obj ' if stem=='sdkcheck' else ''
                execute(f'linq -z -c100h -o{stem}.com crtcpm.obj {stem}.obj {extra}htmms.obj libc.lib')
                execute(stem,b'C SDK PASS' if extra else b'C free 122240')
        finally:
            terminal.close()
            (out/'compiler.log').write_bytes(terminal.data)
        for name in ('example.com','sdkcheck.com'):
            copy('0:'+name,out/name)


if __name__=='__main__':
    build(*(Path(arg).resolve() for arg in sys.argv[1:]))
