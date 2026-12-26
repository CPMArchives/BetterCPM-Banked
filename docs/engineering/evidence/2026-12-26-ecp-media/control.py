"""Use the prior hybrid/native build and the same disposable-media window."""
from pathlib import Path
s=Path('media.py').read_text()
s=s[:s.index("    test('pause'")]+s[s.index("    print('Pending failure'"):]
s=s.replace("t.expect('SH IO',100)","t.expect('Shell IO',100)")
s=s[:s.index("    test('ver /v',ver)",s.index("    print('Pending failure'"))]+"""    test('ver /v',ver,'Push 2','82RESOLVER>runmax',big,'81RESOLVER>ping','Pop 11',count=2)
    print('REPLAY CONFIRMED')
"""+s[s.rindex('finally:'):]
Path('controlrun.py').write_text(s)
