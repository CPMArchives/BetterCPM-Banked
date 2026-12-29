exec((P/'edges.py').read_text())
for raw in ['q','~','!','@']:
    t.type_command('watch');t.expect('WATCH READY',25)
    send(raw);t.expect(prompt,30)
    if raw=='q':
        t.expect(re.escape('> q \r'),5);send(b'\x08');t.expect(r'ROOT\]>   \rA0',8)
    # Read next application. Any stray prefix would change the command.
    key('q','q')
    print('pending during output',raw,'physical retained' if raw=='q' else 'macro cancelled')
exec((P/'extra.py').read_text())
