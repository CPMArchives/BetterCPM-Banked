from pathlib import Path
import re, subprocess, sys, os, time, json, shutil, hashlib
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
assert plat in ('cpmsim','romwbw') and profile in ('62','mms')
rc=plat=='romwbw'
mms=profile=='mms'
k='63' if mms else profile
core=sys.argv[3]=='core'
live=sys.argv[3]=='clock'
pending=sys.argv[3]=='pending'
counter=sys.argv[3] in ("timer","absent")
assert counter or pending or live or core or sys.argv[3]=='recovery'
b=P/'runs'/'protected'/f'{plat}-{k}'
w=P/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=False)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
raw=bytearray((b/'complete.img').read_bytes())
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
for key in ['common','bridge','mms-fixed','system','monitor-window','qdispatch','cpx-monitor','monitor-gates']:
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
updated='rawread' in meta['components']
kindio=meta['components']['printer']['kindio']
fixture=(P.parent/'legacy/device.inc').read_text()
assert fixture.count('CP 4\n')==1
fixture=fixture.replace('CP 4\n','CP 8\n')
if updated and pending:
    assert fixture.count('        CP 14')==1
    # Replace the unused transient error case in this fixture only.
    fixture=fixture[:fixture.index('        CP 14')]+'        CP 16\n        JR Z,PENDING\n'+fixture[fixture.index('LATE:'):]
def driver(name,cls,base,n,mask,cap,init,undo='        RET',ver=1,code=fixture):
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
{code}"""
    mod=leaf.package(name.upper(),name.upper(),asm(name,0,body),17,large=True,caps=0xdaad)
    put(name+'.rsx',mod)
    return mod
sio=(2,160,4,3,3)
driver('both',*sio,'        LD A,3\n        RET')
commands=list(enumerate(('clear','first','second','printer','auto','prefer','other','off','clock','invalid')))
for name,row in [('rtc',(1,192,1,1,1)),('ctc',(3,136,4,15,4)),('sio',sio)]:
    driver(name,*row,f'        LD A,{row[3]}\n        RET',code=(P/(name+'.inc')).read_text().format(unit=unit))
driver('bad',*sio,'        XOR A\n        RET')
driver('mask',*sio,'        LD A,4\n        RET')
driver('vers',*sio,'        LD A,3\n        RET',ver=2)
def client(name,service,steps):
    code="""        LD C,182
        LD DE,REQUEST
        CALL 5
        OR A
        JP NZ,FAIL
        LD (ENTER+1),HL
"""
    for inp,out in steps:
        code+=f"""        LD E,{inp}
        CALL ENTER
        OR A
        JP NZ,FAIL
        LD A,L
        CP {out}
        JP NZ,FAIL
"""
    put(name+'.com',asm(name,256,code+f"""        LD DE,OK
        JR SHOW
FAIL:   LD DE,BAD
SHOW:   LD C,9
        JP 5
ENTER:  JP 0
REQUEST: DB 1,20,0,0,'{service.upper():4}',1,0
        DS 10,0
OK:     DB ' PASS',13,10,'$'
BAD:    DB ' FAIL',13,10,'$'"""))
client('arm','ctc',[(2,2),(255,1)])
client('expire','ctc',[(0,1),(255,0),(255,0)])
client('seconds','rtc',[(1,i%60) for i in range(1,61)])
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
apps={'dripip':'dri-pip/PIP-1.5-reference.COM','dridump':'dri-dump/DUMP.COM','dried':'dri-ed/ED-CPM22-reference.COM','driddt':'dri-ddt/DDT.COM','driasm':'dri-ddt/ASM.COM'}
for name,path in apps.items():
    binary=(R/'third_party'/path).read_bytes()
    assert binary
    put(name+'.com',binary)
    print(name,len(binary),hashlib.sha256(binary).hexdigest())
def file(name,data):put(name,data.encode().ljust(128,b'\x1a'))
file('note.txt','LINE-ONE\r\nLINE-TWO\r\n')
file('letter.txt','Z')
file('tiny.asm','        ORG 100H\r\n        MVI C,0\r\n        JMP 5\r\n        END\r\n')
put('write.com',asm('write',256,"""        LD E,65
        LD C,5
        CALL 5
        LD HL,(1)
        LD DE,12
        ADD HL,DE
        LD C,97
        CALL ENTER
        LD DE,DONE
        LD C,9
        JP 5
ENTER:  JP (HL)
DONE:   DB ' done',13,10,'$'"""))
probe('left',[(20,2),(22,97),('S',255)])
probe('right',[(20,0),('S',255)])
probe('letter',[(20,1),(22,90)])
put('multi.txt',b'ABCDEFGHIJKLMNOP'.ljust(128,b'\x1a'))
from credit import Managed,Paste
data=(b'\x1dR\x1dS'+bytes(range(33,127)))*2+b'END!'
assert len(data)==200
put('burst.com',asm('burst',256,(P/'burst.inc').read_text())+data)
print('media',hashlib.sha256((w/'boot.img').read_bytes()).hexdigest())
if live:
    # An HBIOS interbank copy can replace page 1 underneath the caller.
    init='        LD A,1\n        RET'
    if rc and mms:
        init='        LD A,(IX+0)\n        CP 64\n        JR NC,FAILED\n'+init
    driver('time',1,192,1,1,1,init,code=(P/('rtc-romwbw-63.inc' if rc and mms else f'rtc-{plat}.inc')).read_text())
    clientcode=(R/'sdk/banked/client.mac').read_text().split('        ORG 0100H')[1].split('        END')[0]
    put('sample.com',asm('sample',256,clientcode.replace("'TICK'","'TIME'").replace(' counter',' seconds')))
    print('clock media',hashlib.sha256((w/'boot.img').read_bytes()).hexdigest())
if pending:
    if os.getenv('RAW_BOUNDARY'):
        probe('four',[(20,0),(21,4)])
        put('rawtest.com',asm('rawtest',256,'''        LD HL,(1)
        LD DE,3
        ADD HL,DE
        LD (STATUS+1),HL
        ADD HL,DE
        LD (KEY+1),HL
        ADD HL,DE
        LD (OUTP+1),HL
        ADD HL,DE
        LD (PRINT+1),HL
        LD C,35
        CALL OUTP
WAIT:   CALL STATUS
        OR A
        JR Z,WAIT
        LD C,90
        CALL PRINT
        LD C,64
        CALL OUTP
READ:   CALL KEY
        CP 33
        JP Z,0
        LD C,A
        CALL OUTP
        JR READ
KEY:    JP 0
STATUS: JP 0
OUTP:   JP 0
PRINT:  JP 0'''))
    if not rc:
        driver('port',*sio,'        LD A,3\n        RET',code=(P/'ports.inc').read_text().format(unit=unit))
    probe('held',[(20,1),(21,1),(22,90),('S',0)])
    probe('settled',[(20,2),(21,2),(22,90),('S',255)])
    probe('raw',[(2,2)])
    if updated:probe('stuck',[(2,2),(16,0)])
    if os.getenv('QUEUE_PROBE'):
        probe('busy',[(2,2),(11,0)])
        probe('quiet',[(20,0),(21,16),('S',0)])
        # BIOS CONST leaves the offered S unread until the LIST hook executes.
        put('early.com',asm('early',256,"""        LD C,9
        LD DE,MSG
        CALL 5
WAIT:   LD HL,(1)
        LD DE,3
        ADD HL,DE
        CALL GO
        OR A
        JR Z,WAIT
        LD E,90
        LD C,5
        CALL 5
        LD C,1
        CALL 5
        CP 83
        JP NZ,0
        LD C,9
        LD DE,OK
        JP 5
GO:     JP (HL)
MSG:    DB 'QUEUE NOW$'
OK:     DB 'EARLY S PRESERVED$'"""))
    print('pending media',hashlib.sha256((w/'boot.img').read_bytes()).hexdigest())
if counter:
    assert rc
    driver('ctch',3,136,4,15,4,'        LD A,8\n        RET',code=(P/'counter.inc').read_text())
    client('start','ctch',[(1,255 if sys.argv[3]=='absent' else 1)])
    client('stop','ctch',[(0,0)])
    print('timer media',hashlib.sha256((w/'boot.img').read_bytes()).hexdigest())
root=Path(os.environ.get('DRIVER_LAB',R.parent/'PlatformLab')).resolve()
if rc:
    volume=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(volume)+volume)
    sim=Path(os.environ.get('DRIVER_ACIA_SIM',root/'RC2014/rc2014-usb'))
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
if sys.argv[3]=="absent":cmd.remove("-c")
t=(Terminal if counter or live or core else Managed)(sim,w,command=cmd)
prompt=r'\rA0[^\r\n]*>  \rA0[^\r\n]*> '
def send(data):
    if isinstance(data,str):data=data.encode()
    os.write(t.master,data)
def raw_action(key):
    # A raw link has no receipt channel. Pace the two physical keys.
    send(b'\x1d')
    time.sleep(.15)
    send(key)
def test(command,expected=''):
    print('RUN',repr(command),flush=True)
    i=len(t.data)
    t.type_command(command)
    t.expect(prompt,240 if rc else 7)
    text=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print(repr(text if command.startswith('dridump') else text[-280:]),flush=True)
    assert expected in text
    if mms and command=='stat mem':
        assert ('244,992 bytes' if rc else '122,240 bytes') in text
    return text
def big():test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',300)
        time.sleep(.5);send('2');time.sleep(.3);send('\r')
    t.expect(prompt,360 if rc else 7)
    if rc and profile=='mms':
        test('assign m:=md0:','M:=MD0:0')
        test('assign m:=')
        test('mmsinit','MMS active')
    test('stat mem','MMS 1.0 active' if profile=='mms' else 'KiB')
    big()
    def route(cmd,n):test(cmd,'Refused' if n<0 else 'Route '+str(n))
    def load(name):test('rsx load '+name,'RSX updated')
    def unload(name):test('rsx unload '+name,'RSX updated')
    def dialog(cmd,events):
        i=len(t.data)
        t.type_command(cmd)
        for rx,answer in events:
            t.expect(rx,220 if rc else 5)
            if cmd.startswith(('driddt','dried')):
                for ch in answer:
                    send(ch)
                    if ch.isprintable():t.expect(re.escape(ch),15)
            else:
                send(answer)
        t.expect(prompt,240 if rc else 5)
        out=t.data[i:].decode('latin1').split('\r\n',1)[-1]
        print(cmd,repr(out[-240:]),flush=True)
        return out
    def suite(tag):
        print('SUITE',tag)

        test('dripip lst:=note.txt')
        test('dripip '+tag+'.txt=note.txt')
        test('dridump note.txt','0000 4C 49 4E 45 2D 4F 4E 45')
        test('driasm tiny','END OF ASSEMBLY')
        assert 'COPYRIGHT' in dialog('driddt',[(r'\n-', 'd100,10f\r'),(r'\n-','g0\r')])
        dialog('dried '+tag+'.doc',[(r'\*','i\r'),('1:','HELLO\r'),('2:','\x1a'),(r'\*','e\r')])
    if counter:
        load('ctch')
        test('start','PASS')
        if sys.argv[3]=='timer':
            test('rsx unload ctch','RSX rejected')
            test('stop','PASS')
        unload('ctch')
        big()
        print('CTC VERIFIED',sys.argv[3])
    elif live:
        load('time')
        route('auto',1)
        vals=[]
        for _ in range(2):
            start=time.time()
            out=test('sample',' seconds')
            end=time.time()
            val=int(re.search(r'([0-9]{2}) seconds',out)[1])
            print('seconds',val,'host',int(start)%60,int(end)%60)
            assert 0<=val<60 and val in {x%60 for x in range(int(start)-1,int(end)+2)}
            vals.append(val)
            time.sleep(1.1)
        assert vals[0]!=vals[1]
        route('off',5)
        unload('time')
        if rc and mms:
            load('ctc')
            load('sio')
            test('rsx load time','RSX rejected')
            unload('sio')
            unload('ctc')
            print('UNSAFE PLACEMENT REFUSED')
        big()
        print('CLOCK VERIFIED')
    elif core:
        for name in ('bad','mask','vers'):
            test('rsx load '+name,'RSX rejected')
        load('rtc')
        route('auto',1)
        load('ctc')
        load('sio')
        test('rsx load both','RSX rejected')
        route('first',1)
        test('list')
        test('arm','PASS')
        for name in ('rtc','sio','ctc'):
            test('rsx unload '+name,'RSX rejected')
        for _ in range(2):
            test('get note.txt','LOADED')
            assert '|LINE-ONE|' in dialog('peek 100 107',[(r'\^C quit','\x03')])
            test('ver /v','BetterCP/M Banked')
        test('get 00ff note.txt','PROTECTED MEMORY')
        test('get fff0 note.txt','FILE WILL NOT FIT')
        test('seconds','PASS')
        test('write',' done')
        test('left','PASS')
        route('second',2)
        test('right','PASS')
        test('dripip lst:=letter.txt')
        test('letter','PASS')
        route('first',1)
        test('left','PASS')
        big()
        suite('live')
        test('expire','PASS')
        unload('ctc')
        route('off',5)
        unload('rtc')
        test('screen')
        route('clear',0)
        unload('sio')
        if os.getenv('ADMISSION_PROBE'):
            # Three successful loads above. Failed trials must not spend a slot.
            for _ in range(3):
                load('rtc')
                unload('rtc')
            load('rtc')
            test('rsx load ctc','RSX rejected')
            route('auto',1)
            test('seconds','PASS')
            route('off',5)
            unload('rtc')
            test('rsx load ctc','RSX rejected')
            print('SEVEN ADMISSIONS VERIFIED')
        big()
        test('stat mem','MMS 1.0 active' if mms else 'KiB')
        print('BOOT COMPLETE')
    else:
        import socket
        # Separate operator endpoint. Input multiplexing happens before the UART.
        operator,adapter=socket.socketpair()
        def wire(data):
            for c in data:
                before=t.receipts
                send(bytes([c]))
                if not updated:
                    time.sleep(.12 if rc else .025)
                    continue
                deadline=time.monotonic()+20
                while t.receipts==before:
                    assert time.monotonic()<deadline,(c,before,t.data[-100:])
                    t.drain(.05)
                assert t.receipts==before+1
        def action(c):
            operator.sendall(c)
            code=adapter.recv(1)
            assert code in (b'R',b'S')
            wire(b'\x1d'+code)
        def event(rx):
            t.expect(rx,120 if rc else 6)
            if rx.endswith('\x07') or rx.endswith(r'\x07'):
                print('Printer unavailable. Press Ctrl-] then R to retry or S to skip.')
        if pending and os.getenv('RAW_BOUNDARY'):
            load('both')
            route('first',1)
            test('list')
            question='LIST Ctrl-] R retry/S skip'
            def case(first, following, expected, gate=None, full=False):
                test('gone','PASS')
                test('raw','PASS')
                t.type_command('rawtest')
                event('#')
                start=len(t.data)
                if gate:
                    (w/'atL').unlink(missing_ok=True)
                    (w/'pauseL').touch()
                send(first)
                if gate:
                    limit=time.monotonic()+120
                    while not (w/'atL').exists():
                        assert time.monotonic()<limit, 'missing ACIA gate'
                        time.sleep(.01)
                    send(gate)
                    time.sleep(.1)
                    (w/'pauseL').unlink()
                event(question)
                for byte in following:
                    send(bytes([byte]))
                    time.sleep(.15)
                if full:
                    event('LIST skipped')
                else:
                    for _ in range(8):t.drain(.1)
                    before=t.data[start:]
                    assert b'@' not in before and before.count(question.encode())==1,before
                    for key in 'RrR':
                        raw_action(key)
                        event(question)
                    raw_action('s')
                event(re.escape('@'+expected.decode('ascii')))
                send('!')
                event(prompt)
                result=t.data[start:]
                assert result.count(question.encode())==(1 if full else 4)
                assert result.split(b'@',1)[1].startswith(expected+b'\r'),result
                assert not (w/'overrun').exists()
                print('RAW',repr(expected),repr(result))
                test('zero' if full else 'four','PASS')
                if gate:
                    log=(w/'order').read_text().splitlines()
                    order=['TX 4C','RX %02X'%gate[0],'TX 49']
                    assert any(log[i:i+3]==order for i in range(len(log)-2)),order
                    print('PROMPT ORDER',order)
            if rc:
                for key in (b'S',b'R'):
                    case(b'X',b'',b'X'+key,key)
            for key in (b'R',b'r',b'S',b's'):
                case(key,b'\x03',key+b'\x03')
            case(b'X',b'RrSs12',b'XRrSs12')
            case(b'X',b'\x1d\x1d\x1d?S',b'X\x1d?S')
            case(b'X',b'ABCDEFGH',b'XABCDEFGH',full=True)
            test('screen')
            big()
            print('RAW BOUNDARIES VERIFIED')
            sys.exit(0)
        if pending and not rc and not os.getenv('QUEUE_PROBE'):
            load('port')
            route('first',1)
            test('list')
            test('write',' done')
            route('second',2)
            test('dripip lst:=letter.txt')
            test('screen')
            route('clear',0)
            unload('port')
            deadline=time.monotonic()+5
            while not (w/'auxiliaryout.txt').exists() or not (w/'auxiliaryout.txt').stat().st_size:
                assert time.monotonic()<deadline
                time.sleep(.02)
            assert (w/'printer.txt').read_bytes()==b'Aa'
            assert (w/'auxiliaryout.txt').read_bytes()==b'Z'
            print('PORTS VERIFIED')
        load('both')
        route('first',1)
        test('list')
        if pending:
            if os.getenv('QUEUE_PROBE'):
                test('busy','PASS')
                t.type_command('dripip lst:=letter.txt')
                event('LIST Ctrl-] R retry/S skip')
                raw_action('r')
                event('LIST Ctrl-] R retry/S skip')
                raw_action('s')
                event(prompt)
                test('quiet','PASS')
                print('BUSY VERIFIED, 16 attempts, no accepted byte')
                test('gone','PASS')
                test('raw','PASS')
                t.type_command('dripip')
                event(r'\*')
                def enter(data):
                    for ch in data:
                        send(ch)
                        event(re.escape(ch))
                    send('\r')
                enter('lst:=multi.txt')
                event('LIST Ctrl-] R retry/S skip')
                for ch in 'copy.txt':
                    send(ch)
                    time.sleep(.15)
                event('LIST skipped')
                event(r'\*')
                event('copy[.]txt')
                enter('=multi.txt')
                event(r'\*')
                send('\r')
                event(prompt)
                test('zero','PASS')
                print('QUEUE FULL SKIP VERIFIED, ninth key = copied file')
                t.type_command('early')
                event('QUEUE NOW')
                send('S')
                event('LIST Ctrl-] R retry/S skip')
                raw_action('r')
                event('LIST Ctrl-] R retry/S skip')
                raw_action('s')
                event('EARLY S PRESERVED')
                event(prompt)
            elif updated:
                test('gone','PASS')
                test('raw','PASS')
                t.type_command('dripip')
                event(r'\*')
                def line(data):
                    for ch in data:
                        send(ch)
                        event(re.escape(ch))
                    send('\r')
                line('lst:=multi.txt')
                question='LIST Ctrl-] R retry/S skip'
                event(question)
                raw_action('r')
                event(question)
                send('c')
                time.sleep(.2)
                raw_action('s')
                event(r'\*')
                event('c')
                line('opy.txt=multi.txt')
                event(r'\*')
                send('\r')
                event(prompt)
                print('RAW RETRY SKIP AND TYPEAHEAD VERIFIED')
            if not os.getenv('QUEUE_PROBE'):
                test('late','PASS')
                t.type_command('dripip lst:=letter.txt')
                event('\x07')
                if updated:
                    # No operator socket. Follow the guest instruction directly.
                    event('LIST Ctrl-] R retry/S skip')
                    send(b'\x1d')
                    timeout=time.monotonic()+10
                    received=t.receipts
                    while t.receipts==received:
                        assert time.monotonic()<timeout
                        t.drain(.05)
                    send(b'S')
                else:
                    action(b'S')
                event(prompt)
                test('held','PASS')
                route('clear',-1)
                test('rsx unload both','RSX rejected')
                t.type_command('dripip lst:=letter.txt')
                event('\x07')
                action(b'R')
                event(prompt)
                # The first transfer settled. The second was accepted once.
                test('settled','PASS')
                print('PENDING RESOLVED')
        else:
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
            action(b'R')
            event('\x07')
            assert paste.outstanding()==8
            print('RETRY serviced with 8 outstanding, 192 host-held, zero credit')
            action(b'S')
            event('#')
            print('SKIP serviced without an application read')
            paste.finish()
            assert not (w/'overrun').exists()
            print('Wire receipts',t.receipts,'credits',t.returns-paste.start)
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
            event(r'\*')
            print('PIP',repr(t.data[i:].decode('latin1')))
            pip('')
            event(prompt)
            test('one','PASS')
        if pending and os.getenv('QUEUE_PROBE'):
            test('screen')
        elif updated and pending:
            test('stuck','PASS')
            t.type_command('dripip lst:=letter.txt')
            event(question)
            raw_action('R')
            event(question)
            raw_action('S')
            event(prompt)
            test('held','PASS')
            route('clear',-1)
            test('rsx unload both','RSX rejected')
            print('PERMANENT PENDING OWNERSHIP VERIFIED')
        else:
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
if counter or live or (pending and not updated):sys.exit(0)
for file in [a+'.com' for a in apps]+(['live.txt','live.doc','tiny.hex'] if core else ['copy.txt']):
    cpm('cpmcp','after.img','0:'+file,'back-'+file)
    got=(w/('back-'+file)).read_bytes()
    if file=='live.doc':assert got.startswith(b'HELLO\r\n')
    elif file=='tiny.hex':assert b'0E00C30500' in got.upper()
    else:assert got==(w/{'copy.txt':'multi.txt','live.txt':'note.txt'}.get(file,file)).read_bytes()
print('MEDIA VERIFIED')
