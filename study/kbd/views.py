prompt=r'ROOT\]>  (?: |\r)?A0 \[ROOT\]> '
def view(mode,dvkeys=False,detail=False):
    t.cursor=len(t.data)
    command='kbd /SHOW'+(' j' if dvkeys else '')
    print('window',mode,command)
    if dvkeys:
        for i,c in enumerate(command.translate(rev)):
            send(c);t.expect(re.escape(command[:i+1]),10)
        send('\r')
    else:t.type_command(command)
    t.expect('Macro shadows character',45)
    def snap(name):
        import select
        time.sleep(.2)
        while select.select([t.master],[],[],.3)[0]:
            t.data.extend(os.read(t.master,65536))
        end=len(t.data)
        (w/(mode+'-'+name+'.bin')).write_bytes(t.data[t.cursor0:end])
        t.cursor0=t.cursor=end
    snap('keys')
    if detail:
        send('\r');t.expect('Any key to return',40);snap('detail')
        send('\x1b');t.expect('Macro shadows character',40);snap('back')
    send('\x1b');t.expect(prompt,50);snap('end')
    print('closed')
test('kbd /show','ver')
if profile=='term':
    for name,config,detail in [('ansi','b',True),('dec','x',True),('vt52','l',True)]:
        test('kbd '+config,'Changed')
        if config=='x':
            for i,c in enumerate('monitor dec'.translate(rev)):
                send(c);t.expect(re.escape('monitor dec'[:i+1]),10)
            send('\r');t.expect('TCAP',35);t.expect(prompt,35)
        else:
            t.type_command('monitor '+name);t.expect('TCAP',35);t.expect(prompt,35)
        t.cursor0=len(t.data)
        view(name,config=='x',detail)
        if config=='x':send('\x1d');time.sleep(.3)
        t.type_command('monitor basic');t.expect('Basic console',35);t.expect(prompt,30)
