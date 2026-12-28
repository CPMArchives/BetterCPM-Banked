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
aux=sys.argv[3]=='aux'
b=P/'runs'/('aux' if aux else 'protected')/f'{plat}-{k}'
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
from credit import Managed,Paste
data=(b'\x1dR\x1dS'+bytes(range(33,127)))*2+b'END!'
assert len(data)==200
put('burst.com',asm('burst',256,(P/'burst.inc').read_text())+data)
root=Path(os.environ.get('DRIVER_LAB',R.parent/'PlatformLab')).resolve()
if rc:
    volume=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(volume)+volume)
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
if aux:
    assert not rc
    sim=P/'runs/aux-src/cpmsim/cpmsim'
    cmd=[str(sim)]
    os.mkfifo(w/'auxiliaryin.txt',0o600)
    auxfd=os.open(w/'auxiliaryin.txt',os.O_RDWR|os.O_NONBLOCK)
absent='absent' in sys.argv[3:]
if absent:
    assert rc
    cmd.remove('-R')
    cmd.remove('-c')
t=Managed(sim,w,command=cmd)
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
    test('gone','PASS')
    t.type_command('burst')
    event(r'\x1e\+\x07')
    assert (w/'burst.com').read_bytes().endswith(data) and len(data)==200
    paste=Paste(t,data,wire)
    paste.fill()
    assert paste.sent==8
    import termios
    try:
        termios.tcsendbreak(t.master,0)
    except OSError as err:
        print('PTY BREAK unavailable',err.errno)
    else:
        before=len(t.data)
        for _ in range(5):t.drain(.1)
        print('PTY BREAK visible output',repr(t.data[before:]))
    if aux:
        assert os.write(auxfd,b'R')==1
        print('RETRY sent on independent port 5')
    else:action(b'R')
    event('\x07')
    assert paste.outstanding()==8
    print('RETRY serviced with 8 outstanding, 192 host-held, zero credit')
    if aux:
        assert os.write(auxfd,b'S')==1
        print('SKIP sent on independent port 5')
    else:action(b'S')
    event('#')
    print('SKIP serviced without an application read')
    paste.finish()
    event('ORDER OK')
    event(prompt)
    print('ORDER OK 200 bytes, 200 credit returns, quoted control sequences intact')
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
    action(b'R')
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
    if aux:os.close(auxfd)
disk=(w/'session.ide').read_bytes()[1024:] if rc else (w/'disks/drivea.dsk').read_bytes()
(w/'after.img').write_bytes(disk)
for file in ('copy.txt','dripip.com'):
    cpm('cpmcp','after.img','0:'+file,'back-'+file)
    assert (w/('back-'+file)).read_bytes()==(w/('multi.txt' if file=='copy.txt' else file)).read_bytes()
print('PIP AND COPY VERIFIED')
