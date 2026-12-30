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
{(P.parent/'legacy/device.inc').read_text()}"""
    mod=leaf.package(name.upper(),name.upper(),asm(name,0,body),17,large=True,caps=0xdaad)
    put(name+'.rsx',mod)
    return mod
rtc=(1,192,1,1,1)
sio=(2,160,4,3,3)
ctc=(3,136,4,15,4)
yes='        LD A,1\n        RET'
if 'display' in sys.argv:
    sys.path.insert(0,str(R/'tools/tcap'))
    from screens import program
    put('regtest.com',program(w,'regtest',R/'tools/tcap/region-test.mac'))
else:
    driver('tcap',*rtc,yes)  # Unloaded legacy fixture only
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
put('split.com',asm('split',256,"""        LD HL,(1)
        LD DE,6
        ADD HL,DE
        LD (GET+1),HL
        ADD HL,DE
        LD C,81
        CALL CALLHL
        LD DE,READY
        CALL SHOW
        CALL GET
        CP 29
        JP NZ,0
        LD DE,FIRST
        CALL SHOW
        CALL GET
        CP 97
        JP NZ,0
        LD DE,SECOND
SHOW:   LD C,9
        JP 5
GET:    JP 0
CALLHL: JP (HL)
READY:  DB 'READY$'
FIRST:  DB 'FIRST$'
SECOND: DB 'SECOND$'"""))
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
for name,seq in [('normal',[(2,2),(10,0)]),('delay',[(2,2),(12,0)]),('retry',[(1,1),(12,0)]),('late',[(1,1),(13,0)]),('gone',[(1,1),(15,0)]),('check',[(20,1)]),('finish',[(7,3),(20,1)])]:
    probe(name,seq)
binary=(R/'third_party/dri-pip/PIP-1.5-reference.COM').read_bytes()
assert hashlib.sha256(binary).hexdigest()=='3edca419e4fe5643d21ef62f064ed4c432344b568742f11aca5c887297f3a4ae'
put('dripip.com',binary)
print('DRI PIP',len(binary),hashlib.sha256(binary).hexdigest())
put('letter.txt',b'Z'.ljust(128,b'\x1a'))
put('hook.com',asm('hook',256,"""        LD HL,(1)
        LD (OLD+1),HL
        LD DE,12
        ADD HL,DE
        LD (OUTP+1),HL
        LD HL,TRAP
        LD (1),HL
        LD C,81
OUTP:   CALL 0
        LD DE,FAIL
        JR SAY
TRAP:   LD DE,MSG
SAY:    LD C,9
        CALL 5
OLD:    JP 0
MSG:    DB 'INTERCEPTED$'
FAIL:   DB 'UNEXPECTED$'"""))
for count in (1,8):
    put(f'ahead{count}.com',asm(f'ahead{count}',256,f"""        LD HL,(1)
        LD (OLD+1),HL
        PUSH HL
        LD DE,3
        ADD HL,DE
        LD (STAT+1),HL
        POP HL
        LD DE,12
        ADD HL,DE
        LD (LIST+1),HL
        LD HL,TRAP
        LD (1),HL
        LD E,35
        LD C,2
        CALL 5
STAT:   CALL 0
        OR A
        JR Z,STAT
        LD C,81
LIST:   CALL 0
        LD B,{count}
        LD D,97
READ:   PUSH BC
        PUSH DE
        LD C,1
        CALL 5
        POP DE
        POP BC
        CP D
        JR NZ,WRONG
        INC D
        DJNZ READ
        XOR A
WRONG:  LD DE,KEPT
        JR Z,SAY
        LD DE,BAD
        JR SAY
TRAP:   LD DE,ABORT
SAY:    LD C,9
        CALL 5
OLD:    JP 0
ABORT:  DB 'EARLY ABORT$'
KEPT:   DB 'KEY KEPT$'
BAD:    DB 'BAD KEY$'"""))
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
    bell='\x07'
    gesture='\x1d'
    retry=r'R/A\?'
    def dialog(cmd,events,wanted):
        i=len(t.data)
        print('DIALOG',cmd,flush=True)
        t.type_command(cmd)
        for rx,answer in events:
            t.expect(rx,25 if rc else 6)
            for byte in answer:
                send(byte)
                if len(answer)>1:time.sleep(.15)
        t.expect(prompt,35 if rc else 7)
        out=t.data[i:].decode('latin1').split('\r\n',1)[-1]
        print(repr(out[-180:]),flush=True)
        assert wanted in out
        return out
    if 'display' in sys.argv:
        test('monitor ansi')
        test('regtest')
        big()
        print('DISPLAY COMPLETE')
        sys.exit(0)
    load('both')
    route('first',1)
    test('list')
    test('delay','PASS')
    assert bell not in dialog('ahead1',[('#','a')],'KEY KEPT')
    test('retry','PASS')
    recover=[(bell,gesture),(retry,'r')]*3
    dialog('ahead1',[('#','a')]+recover,'KEY KEPT')
    test('retry','PASS')
    out=dialog('ahead8',[('#','a')]+[(bell,x) for x in 'bcdefgh'],'KEY KEPT')
    assert '?' not in out and out.count(bell)==7
    test('retry','PASS')
    dialog('dripip lst:=letter.txt',recover,'R/A?Z')
    test('check','PASS')
    test('late','PASS')
    dialog('dripip lst:=letter.txt',[(bell,gesture),(r'C/A\?','c')],'C/A?Z')
    test('check','PASS')
    # The proxy owns the UART for the whole command. A distinct local
    # socket carries operator requests. Application paste waits upstream.
    import socket
    test('late','PASS')
    app,queue=socket.socketpair()
    op,admin=socket.socketpair()
    with app,queue,op,admin:
        for sock in (app,queue,op,admin):sock.settimeout(3)
        t.type_command('split')
        t.expect(bell,25)
        app.sendall(b'\x1da')
        op.sendall(b'open')
        assert admin.recv(4)==b'open'
        send(gesture)
        menu=t.expect(r'C/A\?',15).encode()
        admin.sendall(menu)
        assert op.recv(4)==b'C/A?'
        op.sendall(b'c')
        send(admin.recv(1))
        t.expect('QREADY',15)
        for marker in ['FIRST','SECOND']:
            send(queue.recv(1))
            t.expect(marker,12)
        t.expect(prompt,25)
        print('HOST SEPARATION',menu,'queued 1D 61 delivered to BIOS')
    test('check','PASS')
    test('gone','PASS')
    dialog('hook',[(bell,gesture),(retry,'x'),(retry,'a')],'INTERCEPTED')
    dialog('ahead1',[('#','a'),(bell,gesture+'a')],'EARLY ABORT')
    print('SHARED INPUT COLLISION CONFIRMED')
    test('normal','PASS')
    test('screen')
    route('clear',0)
    unload('both')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('COMPLETE')
finally:
    (w/'raw').write_bytes(t.data)
    t.close()
