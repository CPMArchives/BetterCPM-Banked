from pathlib import Path
s=Path('run.py').read_text()
s=s.replace("if platform=='romwbw':\n    raw=", """subprocess.run(['z80asm','-fb','-ospans.com',str(P/'overlap.mac')],cwd=w,check=True)
(w/'sample.dat').write_bytes(bytes(range(128)))
for n in ['spans.com','sample.dat']:cpm(n,'0:'+n)
if platform=='romwbw':
    raw=""")
s=s[:s.index("    test('listdoc ECPDOC.TXT'")]+"""    test('on','CONTROL OK')
    test('rsx load one','RSX updated')
    test('spans','165 reads passed')
    test('runmax','RESOLVER>runmax',big,count=1)
    test('rsx unload xone','RSX updated')
    print('PASS',flush=True)
"""+s[s.index('finally:'):]
s=s.replace("('.history' if extra else '.txt')","'.spans'").replace('50 if platform=="romwbw" else 3','240 if platform=="romwbw" else 9').replace('t.expect(PROMPT,45)','t.expect(PROMPT,140)')
exec(compile(s,'span-run','exec'))
