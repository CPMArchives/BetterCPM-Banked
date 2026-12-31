"""Compose one disposable RomWBW selector test slice. No system device access."""
from pathlib import Path
from tempfile import TemporaryDirectory
from build_banked_tpa import combine
from check_banked_cpx import ide_header,SIZE
import subprocess,sys

def pair(root,mode,firmware):
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        for profile,k in [('base',62),(mode,63)]:
            disk=(root/profile/f'romwbw-{k}/complete.img').read_bytes()
            (w/f'{k}.ide').write_bytes(ide_header(disk)+disk)
        combine(w,w/'62.ide',w/'63.ide',firmware,w/'pair.ide')
        data=(w/'pair.ide').read_bytes()[1024:]
        assert len(data)==SIZE
        (w/'pair').write_bytes(data)
        def cpm(tool,*args):
            subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw',*args],cwd=w,check=True)
        for ext in ['SYS','BAK']:
            name='B2LO.'+ext
            cpm('cpmcp','lo.dsk','0:'+name,name)
            cpm('cpmcp','pair',name,'0:'+name)
        for stem in ['B2LO','B2HI']:
            for ext in ['SYS','BAK']:
                name=stem+'.'+ext
                cpm('cpmcp','pair','0:'+name,'check'+ext)
            assert (w/'checkSYS').read_bytes()==(w/'checkBAK').read_bytes()
            assert (w/'checkSYS').stat().st_size==8192
        return (w/'pair').read_bytes()

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    root,rom,out=map(Path,sys.argv[1:])
    out.mkdir()
    for mode in ('base','tc','plain'):
        image=pair(root,mode,rom.read_bytes())
        for k in (62,63):
            p=out/mode/f'romwbw-{k}'
            p.mkdir(parents=True)
            (p/'drivers.img').write_bytes(image)
