prompt=r'ROOT\]>  (?: |\r)?A0 \[ROOT\]> '
exec((P/'cases.py').read_text().split("if 'resume'")[0])
# prove CCP edit, automatic Return, remap, raw bypass
send('~');t.expect(r'ver \rA0 .*?\]> ver',8);send(b'\x08');t.expect(r've  \rA0 .*?\]> ve',8);send('r');t.expect(r'ver \rA0 .*?\]> ver',8);send('\r');t.expect('BetterCP/M',25);t.expect(prompt,25)
time.sleep(.4);send('!');t.expect('BetterCP/M',25);t.expect(prompt,25)
send('`');t.expect(r'x \rA0 .*?\]> x',8);send(b'\x08');t.expect(r'ROOT\]>   \rA0',12)
key('^x','ABCx')
key('~','v',' e')
cmd('key a');t.expect('KEY READY',30);send(b'\x03');t.expect(prompt,30)
key('~','ver')
test('kbd d','Changed')
key('j\x1djdpps','h\x1djdpps',layout=True,delay=True)
key('~\x7f\x01','~\x7f\x01')
test('kbd b','Changed')
cmd('key u');t.expect('KEY READY',30);send('~');t.expect(':76',10);t.expect(prompt,30)
key('~`','~`')
test('kbd b','Changed')
cmd('cold')
if rc:
    try:t.expect('Boot \\[H=Help\\]:|ROOT\\]>  \\rA0',95)
    except AssertionError:raise
    if b'Boot [H=Help]:' in t.data[t.cursor-30:t.cursor]:
        send('2');time.sleep(.3);send('\r');t.expect(prompt,110)
else:t.expect(prompt,20)
key('~`','~`')
