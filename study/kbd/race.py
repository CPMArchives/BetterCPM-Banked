for raw,letter in [('q','q'),('~','v')]:
    t.type_command('watch');t.expect('WATCH READY',15)
    send(raw);t.expect(prompt,8);t.expect(re.escape('> '+letter+' \r'),5)
    print('pending during output',raw,'arrived as',letter)
    send(b'\x08');t.expect(r'ROOT\]>   \rA0',8)
