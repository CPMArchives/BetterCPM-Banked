"""Use the released CPX suite with single-profile startup and the USB emulator."""
from pathlib import Path
import sys
from test_romwbw_system import Terminal
import check_banked_cpx as release

class PatientTerminal(Terminal):
    def expect(self,pattern,timeout=10,*args,**kwargs):
        return super().expect(pattern,max(180,timeout),*args,**kwargs)

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    source=Path(release.__file__).read_text()
    start=source.index("    term.expect('Enter: boot'")
    end=source.index("    term.expect(prompt,30)",start)
    source=source[:start]+source[end:]
    old="cmd+=['-b','-a','-f'"
    assert source.count(old)==1
    source=source.replace(old,"cmd+=['-b','-8','-c','-R','-f'")
    scope={'__name__':'release_regression'}
    exec(compile(source,release.__file__,'exec'),scope)
    scope['Terminal']=PatientTerminal
    scope['main']()
