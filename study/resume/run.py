from pathlib import Path
import re, subprocess, sys, os, time, json, struct, shutil, hashlib
P=Path(__file__).resolve().parent
R=P.parents[1]
sys.path.insert(0,str(R/'tools'))
from check_banked_calls import assemble
from banked_mms import module
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header
from romwbw_media import DISKDEFS
if not __debug__:raise SystemExit('Assertions required')
plat,profile=sys.argv[1:3]
assert plat in ('cpmsim','romwbw') and profile in ('62','mms','idle')
rc=plat=='romwbw'
mms=profile in ('mms','idle')
k='63' if mms else profile
b=P/'runs'/'protected'/f'{plat}-{k}'
w=P/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=False)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
def word(x):return struct.pack('<H',x)
stock='stock' in sys.argv
ref=P.parent/'drivers'/f'{plat}-{k}-build'
raw=bytearray(((ref/'disk.img') if stock else b/'complete.img').read_bytes())
meta=json.loads((b/'new.json').read_text())
assert meta['common']==int(k)*1024+256
print('image',hashlib.sha256(raw).hexdigest(),'common',meta['common'])
if mms:
    row=meta['components']['mms-fixed']; i=32768+row['offset']
    kernel=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
    assert raw[i:i+512]==kernel.ljust(512,b'Z') and len(kernel)<=512
    print('resident',len(kernel),'slot 512',row['sha256'])
(w/'diskdefs').write_text(DISKDEFS)
(w/'boot.img').write_bytes(raw)
def cpm(tool,*args):subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw',*args],cwd=w,check=True)
def put(name,data):
    (w/name).write_bytes(data)
    cpm('cpmcp','boot.img',name,'0:'+name)
baseline=json.loads((P.parent/'drivers'/f'{plat}-{k}-build'/'full-map.json').read_text())
for key in ['common','bridge','mms-fixed','system']:
    assert baseline['components'].get(key)==meta['components'].get(key),key
assert baseline['rsx']==meta['rsx']
reg=meta['components']['driver-register']
sym=reg['symbols']
print('register bytes',reg['size'],'end',hex(sym['ENDREG']),'leaf bytes',meta['rsx']['resident'])
sys.path.insert(0,str(R/'sdk/banked'))
import leaf
unit=meta['components']['policy']['unit']
for key in ('waiter','budget','control','bios','character-devices','guard','gateway','aliases','policy','printer','driver-register'):
    print(key,meta['components'][key]['size'])
kindio=meta['components']['printer']['kindio']
fixture=(P.parent/'legacy/device.inc').read_text()
assert fixture.count('CP 4\n')==1
fixture=fixture.replace('CP 4\n','CP 8\n')
def driver(name,cls,base,n,mask,cap,init,undo='        RET',ver=1):
    body=f"""KINDIO EQU {kindio}
        JR PUBLIC
        DB 'DR',{ver},{cls},{base},{n},{mask},{cap}
        JR INIT
        NOP
        JR UNDO
        NOP
PUBLIC: LD HL,436
        JR START
UNDO:
{undo}
INIT:   LD A,({sym['LEASE']})
        CP {base}
        JR NZ,FAILED
{init}
FAILED: XOR A
        RET
START:
{fixture}"""
    mod=leaf.package(name.upper(),name.upper(),asm(name,0,body),17,large=True,caps=0xdaad)
    put(name+'.rsx',mod)
    return mod
sio=(2,160,4,3,3)
driver('both',*sio,'        LD A,3\n        RET')
commands=[(0,'clear'),(1,'first'),(2,'second')]
ops=[]
for op,name,label in [(op,name,'AAAAAAAA') for op,name in commands]+[(op,name,label) for name,op,label in ops]:
    put(name+'.com',asm(name,256,f"""
        LD DE,{0x9000+op}
        LD BC,045B5H
        CALL 5
        OR A
        JR NZ,BAD
        LD A,L
        ADD A,48
        LD (VAL),A
        LD DE,MSG
        JR SHOW
BAD:    LD DE,ERR
SHOW:   LD C,9
        JP 5
MSG:    DB 'Route '
VAL:    DB '?',13,10,'$'
ERR:    DB 'Refused',13,10,'$'
        DS 0200H-$,0
        DB '{label}'"""))
for name,n in [('list',128),('screen',64),('null',192)]:
    put(name+'.com',asm(name,256,f"""
        LD C,7
        CALL 5
        AND 63
        OR {n}
        LD E,A
        LD C,8
        CALL 5
        JP 0"""))
def probe(name,seq):
    code=''
    for i,(op,expected) in enumerate(seq,1):
        if isinstance(op,tuple):
            call=f'''        LD E,{op[0]}
        LD C,5
        CALL 5
        LD DE,09116H
        LD BC,045B5H
        CALL 5
        OR A
        JP NZ,FAIL
        LD A,L'''
        else:
            call = "        CALL STATUS" if op=='S' else f"""        LD DE,{0x9100+op}
        LD BC,045B5H
        CALL 5
        OR A
        JP NZ,FAIL
        LD A,L"""
        code+=f"""        LD A,{i}
        LD (IDX),A
{call}
        CP {expected}
        JP NZ,FAIL
"""
    put(name+'.com',asm(name,256,code+"""        LD DE,OK
        JR SAY
FAIL:   ADD A,48
        LD (VALUE),A
        LD A,(IDX)
        ADD A,64
        LD (IDX),A
        LD DE,BAD
SAY:    LD C,9
        JP 5
STATUS: LD HL,(1)
        LD DE,42
        ADD HL,DE
        JP (HL)
OK:     DB ' PASS',13,10,'$'
BAD:    DB 'FAIL '
IDX:    DB '?','='
VALUE:  DB '?',13,10,'$'"""))
for name,seq in [('normal',[(2,2),(10,0)]),('retry',[(1,1),(12,0)]),('late',[(1,1),(13,0)]),('gone',[(1,1),(15,0)]),('zero',[(20,0),(21,1),('S',0)]),('one',[(20,1),(22,90)])]:
    probe(name,seq)
binary=(R/'third_party/dri-pip/PIP-1.5-reference.COM').read_bytes()
assert hashlib.sha256(binary).hexdigest()=='3edca419e4fe5643d21ef62f064ed4c432344b568742f11aca5c887297f3a4ae'
put('dripip.com',binary)
print('DRI PIP',len(binary),hashlib.sha256(binary).hexdigest())
put('letter.txt',b'Z'.ljust(128,b'\x1a'))
put('multi.txt',b'ABCDEFGHIJKLMNOP'.ljust(128,b'\x1a'))
for name in ('direct','admin','pending'):
    native='        LD E,5\n        CALL REQUEST'
    external="""        CALL KEY
        CP 'k'
        JP NZ,FAIL"""
    ready='        LD E,10\n        CALL REQUEST'
    pending=name=='pending'
    body=(P/'diagnostic.inc').read_text().format(accepted=int(pending),total=1+int(pending),
        restore='' if pending else ready,resume=native if name=='direct' else external)
    put(name+'.com',asm(name,256,body))
if sys.argv[3].startswith('boundary'):
    put('burst.com',asm('burst',256,(P/'burst.inc').read_text()))
root=Path(os.environ.get('DRIVER_LAB',R.parent/'PlatformLab')).resolve()
if rc:
    data=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(data)+data)
    sim=root/'RC2014/rc2014-usb'
    rom=root/'RC2014'/'RCZ80_std.rom'
    digest=hashlib.sha256(rom.read_bytes()).hexdigest()
    assert digest=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
    print('ROM',digest)
    cmd=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom),'-i','session.ide']
else:
    (w/'disks/images').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=root/'Banked-linear/cpmsim'
    cmd=[str(sim)]
absent='absent' in sys.argv[3:]
if absent:
    assert rc
    cmd.remove('-R')
    cmd.remove('-c')
t=Terminal(sim,w,command=cmd)
prompt=r'\rA0[^\r\n]*>  \rA0[^\r\n]*> '
def send(data):
    if isinstance(data,str):data=data.encode()
    os.write(t.master,data)
def test(command,expected=''):
    print('RUN',repr(command),flush=True)
    i=len(t.data)
    t.type_command(command)
    t.expect(prompt,100 if rc else 7)
    text=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print(repr(text if command.startswith('dridump') else text[-280:]),flush=True)
    assert expected in text
    return text
def big():test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',90)
        time.sleep(.5);send('2');time.sleep(.3);send('\r')
    t.expect(prompt,130 if rc else 7)
    if rc and profile=='mms':
        test('assign m:=md0:','M:=MD0:0')
        test('assign m:=')
        test('mmsinit','MMS active')
    test('stat mem','MMS 1.0 active' if profile=='mms' else 'KiB')
    big()
    def route(cmd,n):test(cmd,'Refused' if n<0 else 'Route '+str(n))
    def load(name):test('rsx load '+name,'RSX updated')
    def unload(name):test('rsx unload '+name,'RSX updated')
    import socket
    # Separate operator endpoint. Input multiplexing happens before the UART.
    operator,adapter=socket.socketpair()
    def wire(data):
        for c in data:
            send(bytes([c]))
            time.sleep(.12 if rc else .025)
    def app(data):wire(data.replace(b'\x1d',b'\x1d\x1d'))
    def action(c):
        operator.sendall(c)
        code=adapter.recv(1)
        assert code in (b'R',b'S')
        wire(b'\x1d'+code)
    def event(rx):t.expect(rx,40 if rc else 6)
    load('both')
    route('first',1)
    test('list')
    if sys.argv[3].startswith('boundary'):
        for depth in (7,8):
            test('gone','PASS')
            t.type_command('burst')
            event('\x07')
            data=bytes(range(103,32,-1))
            app(data[:depth])
            action(b'S')
            if depth==7:
                event('#')
                app(data[depth:])
                event('ORDER OK')
                event(prompt)
                print('7 forwarded, 64 withheld and then delivered in order')
            else:
                try:
                    t.expect('#|ROOT|FAILED',6)
                except AssertionError as err:
                    assert str(err).startswith('timeout waiting') and t.process.poll() is None
                    print('8 forwarded, Skip blocked for 6s with guest running')
                else:
                    raise AssertionError('full queue behavior changed')
        sys.exit(0)
    for name in ('direct','admin','pending'):
        test('late' if name=='pending' else 'gone','PASS')
        i=len(t.data)
        print('START',name)
        t.type_command(name)
        event('\x07')
        action(b'S')
        event('EDITING')
        app(b'\x1dR\x1dS')
        event('ARMED')
        if name!='direct':
            action(b'R')
            app(b'k')
        if name=='pending':
            event('\x07')
            action(b'R')
        event(prompt)
        out=t.data[i:].decode('latin1').split('\r\n',1)[-1]
        print(repr(out))
        assert 'Z CONTINUED' in out and out.count('\x07')==1+(name=='pending')
        if name=='pending':assert 'ARMED\x07FZ CONTINUED' in out
    test('gone','PASS')
    t.type_command('dripip lst:=multi.txt')
    event('\x07')
    action(b'S')
    event(prompt)
    test('zero','PASS')
    test('retry','PASS')
    t.type_command('dripip')
    event(r'\*')
    i=len(t.data)
    def pip(line):
        for ch in line:
            send(ch)
            event(re.escape(ch))
        send('\r')
    pip('lst:=multi.txt')
    event('\x07')
    action(b'S')
    event(r'\*')
    pip('copy.txt=multi.txt')
    event(r'\*')
    # Open the operator window after the copy, while PIP is still at *.
    panel=w/'panel'
    panel.mkdir()
    line=t.data[i:].decode('ascii').split('*')[-2].strip()
    assert line=='copy.txt=multi.txt',line
    ui=Terminal(sys.executable,panel,command=[sys.executable,str(P/'panel.py'),line])
    try:
        ui.expect('Resume printing',8)
        os.write(ui.master,b'R')
        ui.expect("PANEL CLOSED",8)
        assert ui.process.wait(timeout=8)==0
    finally:
        ui.close()
    choice=(panel/'choice').read_bytes()
    assert choice==b'R'
    print('HOST WINDOW text, attributes and cursor restored')
    action(choice)
    pip('lst:=letter.txt')
    for _ in range(2):
        event('\x07')
        action(b'R')
    event(r'Z\*')
    print('PIP',repr(t.data[i:].decode('latin1')))
    pip('')
    event(prompt)
    test('one','PASS')
    test('normal','PASS')
    test('screen')
    route('clear',0)
    unload('both')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('BOOT COMPLETE')
finally:
    (w/'raw').write_bytes(t.data)
    t.close()
disk=(w/'session.ide').read_bytes()[1024:] if rc else (w/'disks/drivea.dsk').read_bytes()
(w/'after.img').write_bytes(disk)
for file in ('copy.txt','dripip.com'):
    cpm('cpmcp','after.img','0:'+file,'back-'+file)
    assert (w/('back-'+file)).read_bytes()==(w/('multi.txt' if file=='copy.txt' else file)).read_bytes()
print('PIP AND COPY VERIFIED')
