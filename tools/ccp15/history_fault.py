"""Inject a bad descriptor in the private linker, never in the original disk."""
import sys,os
from pathlib import Path
from tempfile import TemporaryDirectory
import integrate
from compose import compose
from direct import run

def trial(root,lab):
    os.environ['BCPM_DIRECT']='1'
    original=integrate.assemble
    for size,address in [(65535,0x6ef4),(400,0x6ef4),(64,0x100),(64,0xfff0),(64,0x72f0)]:
        def inject(w,assembler,tag,text,start):
            if tag=='history':
                marker='        CALL GET0\n        LD HL,(038F8H)'
                assert text.count(marker)==1
                text=text.replace(marker,f'''        CALL GET0
        LD HL,{size}
        LD (038F8H),HL
        LD HL,{address}
        LD (038FAH),HL
        LD HL,(038F8H)''')
            return original(w,assembler,tag,text,start)
        integrate.assemble=inject
        try:
            with TemporaryDirectory() as tmp:
                compose(root/'base-out/cpmsim-63',Path(tmp)/'base/cpmsim-63',False,False)
                os.environ['CCP_LIMITS']='1'
                run(Path(tmp),lab,'base','cpmsim','63')
                print('descriptor recovery',size,address)
        finally:
            integrate.assemble=original

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    trial(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
