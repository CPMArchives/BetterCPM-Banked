from pathlib import Path
s=Path('run.py').read_text()
s=s[:s.index('    if extra:')]+"""    test('rsx load one','RSX updated')
    test('menu','TOOLS SAVED 4 LINE 125','RESOLVER>runmax',big,'MENU VERIFIED 36 POP 0',count=1)
    test('rsx unload xone','RSX updated')
    test('submit ecptest','DOCUMENT PASS','BATCHDONE',count=1)
    test('xlate','RESOLVER>','[?]',count=1)
    test('wide','A'*121+'Z',count=1)
    test('runmax',big,count=1)
    test('ver /v',ver)
    assert b'PROBE FAILED' not in t.data
    print('PASS')
"""+s[s.index('finally:'):]
exec(compile(s,'quick','exec'))
