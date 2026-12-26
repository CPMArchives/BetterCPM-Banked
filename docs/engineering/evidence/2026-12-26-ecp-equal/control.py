from pathlib import Path
s=Path('testqueue.py').read_text()
i=s.index("    test('submit same'")
j=s.index("    test('ver /v',ver)",i)
s=s[:i]+"""    test('submit same','D2RESOLVER>PING',count=1)
    test('submit eq','D2RESOLVER>PING',count=1)
    test('submit aware','E1RESOLVER>PING',count=1)
    test('submit deq','D2RESOLVER>PING',count=1)
    test('rsx unload shll','RSX updated')
"""+s[j:]
Path('old.py').write_text(s.replace('len(packets)==5','len(packets)==2'))
