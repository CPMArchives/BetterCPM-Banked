"""Run the release driver regression on a private copy of the new host."""
import sys,os,shutil
from pathlib import Path
from tempfile import TemporaryDirectory

root=Path(__file__).resolve().parents[2]
script=root/'study/device-io/product.py'
lab,mode,machine,k=sys.argv[1:]
base=Path(lab).resolve()
p=f'{machine}-{k}'
src=base/'profiles'/(mode+'-out')/p
with TemporaryDirectory() as tmp:
    w=Path(tmp)
    dest=w/p
    (dest/'providers').mkdir(parents=True)
    shutil.copyfile(src/'new.json',dest/'new.json')
    for name in ('complete.img','drivers.img'):
        shutil.copyfile(base/os.environ.get('CCP_MEDIA','composed')/mode/p/name,dest/('providers' if name=='drivers.img' else '')/name)
    os.environ['DRIVER_PRODUCT']=tmp
    sys.argv=[str(script),machine,'mms' if k=='63' else '62','irq' if machine=='romwbw' else 'port']
    code=script.read_text().replace("w=P/'runs'", "w=Path(os.environ['DRIVER_PRODUCT'])/'runs'")
    code=code.replace("    big()\n    def route","    test('b2stat','+')\n    test('cpx list','RCP.CPX')\n    big()\n    test('b2stat','-')\n    def route")
    if mode=='plain':
        assert k=='63'
        sys.argv[2]='63'
        code=code.replace("profile in ('62','mms')","profile in ('62','mms','63')")
    if machine=='cpmsim':
        # Use the release harness's private AUX reader for exact byte tests.
        os.environ.setdefault('DRIVER_LAB',str(root.parent/'PlatformLab'))
        guest=w/'product.py'
        guest.write_text(code.replace('R=P.parents[1]',f'R=Path({str(root)!r})'))
        wrapper=(script.parent/'private_aux.py').read_text()
        os.chdir(w)
        sys.argv=['private_aux.py','product.py',*sys.argv[1:]]
        exec(compile(wrapper,'private_aux.py','exec'),{})
    exec(compile(code,str(script),'exec'),dict(__file__=str(script),__name__='__main__'))
