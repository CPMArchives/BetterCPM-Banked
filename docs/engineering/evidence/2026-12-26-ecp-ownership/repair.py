"""Follow-up only. Construct new disposable images using the unchanged builds."""
from pathlib import Path
import sys,subprocess
mode,platform=sys.argv[1:]
script=Path(sys.argv[0]).with_name('cancel.py').read_text()
script=script.replace("else '.cancel'", "else '.repair'")
script=script.replace("    assert b'PASTLIMIT'", """    test('submit two;ping','D2RESOLVER>PING','D1RESOLVER>PING','DONE','43RESOLVER>ping',count=3)
    test('runmax','03RESOLVER>runmax',big,count=1)
    assert b'PASTLIMIT'""")
if mode=='explicit':
    source=Path('aware.mac').read_text()
    assert source.count('        CP 254')==1
    source=source.replace('        CP 254','''        PUSH AF
        LD DE,04253H
        LD C,245
        CALL 5
        POP AF
        CP 254''')
    name=platform+'fix'
    Path(name+'.mac').write_text(source)
    subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],check=True)
    script=script.replace("source=Path('trial.py').read_text()",f"source=Path('trial.py').read_text().replace('aware.com','{name}.com')")
else:
    # A real empty file returns zero normally. For refusal on a nonempty
    # queue discard the wrapper return and enter CS_ERROR before CS_DROP.
    patch=Path('shell/patch.py').read_text()
    patch=patch.replace('    c[-2:]=',"""    assert bytes(c[0x1a3:0x1a9])==bytes.fromhex('cd5248b72812')
    assert bytes(c[0x1b8:0x1bb])==bytes.fromhex('cd0c17')
    code=bytes.fromhex('cd5248 b7 c0 3a7c49 b7 c8 e1 c3b81f')
    assert not any(c[0x1fe0:0x1fe0+len(code)])
    c[0x1fe0:0x1fe0+len(code)]=code
    c[0x1a3:0x1a6]=bytes.fromhex('cde03d')
    c[-2:]= """)
    name=platform+'patch'
    Path(name+'.py').write_text(patch)
    script=script.replace("source=Path('trial.py').read_text()",f"source=Path('trial.py').read_text().replace('from shell.patch import','from {name} import')")
exec(compile(script,'cancel.py','exec'))
