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
mode=sys.argv[3]
fault=mode in ('wrong','stall','burst')
serial=mode=='sio' or fault
assert mode in (('irq','noirq','sio','wrong','stall','burst') if rc else ('port',))
b=Path(os.environ['DRIVER_PRODUCT'])/f'{plat}-{k}'
w=P/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=False)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
raw=bytearray((b/'providers'/('sio.img' if serial else 'drivers.img')).read_bytes())
print('system',hashlib.sha256((b/'complete.img').read_bytes()).hexdigest())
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
if rc:
    client('ticks','ctch',[(n,0 if mode=='noirq' else 3) for n in (32,64,128,32,64)])
clientcode=(R/'sdk/banked/client.mac').read_text().split('        ORG 0100H')[1].split('        END')[0]
put('sample.com',asm('sample',256,clientcode.replace("'TICK'","'TIME'").replace(' counter',' seconds')))
put('multi.txt',b'ABCDEFGHIJKLMNOP'.ljust(128,b'\x1a'))
root=Path(os.environ.get('DRIVER_LAB',R.parent/'PlatformLab')).resolve()
if mode=='wrong':
    # Non-mutating LIST query 9003h must find no provider. Encode both
    # nibbles of the complete IOBYTE so the host can compare snapshots.
    put('unbound.com',asm('unbound',256,"""        LD DE,09003H
        LD BC,045B5H
        CALL 5
        OR A
        JP Z,0
        LD C,7
        CALL 5
        LD B,A
        AND 15
        ADD A,65
        LD (LO),A
        LD A,B
        RRCA
        RRCA
        RRCA
        RRCA
        AND 15
        ADD A,65
        LD (HI),A
        LD DE,MSG
        LD C,9
        JP 5
MSG:    DB 'UNBOUND '
HI:     DB 0
LO:     DB 0,13,10,'$'"""))
if rc:
    volume=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(volume)+volume)
    sim=root/'RC2014/rc2014-usb'
    if mode in ('stall','burst'):
        sim=Path(os.environ['DRIVER_FAULT_SIM']).resolve()
        # A stale build can boot normally without ever injecting the fault.
        if b'mask=%02x before=%02x after=%02x' not in sim.read_bytes():
            raise SystemExit('Rebuild the diagnostic emulator with --driver-faults')
    elif mode=='sio':sim=Path(os.environ['DRIVER_SIO_SIM']).resolve()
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
if sys.argv[3] in ("absent","noirq"):cmd.remove("-c")
if serial and mode!='wrong':cmd[2]="-s"
t=Terminal(sim,w,command=cmd)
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

    if fault:
        if mode=='wrong':
            def snapshot():
                start=len(t.data)
                test('unbound','UNBOUND ')
                return re.search(rb'UNBOUND ([A-P]{2})',t.data[start:])[1]
            prior=snapshot()
            test('rsx load siob','RSX rejected')
            test('dvr b','LIST route refused')
            assert snapshot()==prior
            print('UNBOUND IOBYTE UNCHANGED',hex((prior[0]-65)*16+prior[1]-65))
        else:
            load('siob')
            test('dvr b','LIST route updated')
            test('dvr a','LIST route refused')
            out=w/'channel-b.bin'
            initial=out.read_bytes() if out.exists() else b''
            test('write',' done')
            before=initial+b'Aa'
            assert out.read_bytes()==before
            if mode=='stall' and os.getenv('CANCEL_PROBE'):
                for decision in ('S','R'):
                    (w/'blocked').unlink(missing_ok=True)
                    (w/'stall').touch()
                    t.type_command('dripip lst:=letter.txt')
                    q='LIST Ctrl-] R retry/S skip'
                    t.expect(q,150)
                    assert (w/'blocked').exists()
                    for key in 'rRr':
                        raw_action(key)
                        t.expect(q,150)
                        assert out.read_bytes()==before
                    if decision=='R':
                        (w/'stall').unlink()
                        before+=b'Z'
                    raw_action(decision)
                    t.expect(prompt,150)
                    (w/'stall').unlink(missing_ok=True)
                    test('ver /v','BetterCP/M Banked')
                    assert out.read_bytes()==before
                    print('AFTER THREE RETRIES',decision,repr(before[len(initial):]))
                assert b'BAD INT' not in t.data
                print('CANCELLATION VERIFIED')
                sys.exit(0)
            with_ctc = mode=='burst' and os.environ.get('BURST_CTC')=='1'
            if with_ctc:
                load('ctch')
                test('ticks','PASS')
            for keys in ([b'RS\x03'] if mode=='burst' else [b'',b'R']):
                (w/'blocked').unlink(missing_ok=True)
                (w/'stall').touch()
                if mode=='burst':
                    (w/'holdpoll').touch()
                    t.type_command('dripip')
                    t.expect(r'\*',150)
                    def line(data):
                        for ch in data:
                            send(ch)
                            t.expect(re.escape(ch),30)
                        send('\r')
                    start_pip=len(t.data)
                    line('lst:=letter.txt')
                else:
                    t.type_command('dripip lst:=letter.txt')
                deadline=time.monotonic()+180
                while not (w/'blocked').exists():
                    assert time.monotonic()<deadline
                    time.sleep(.02)
                if mode=='burst':
                    send(keys)
                    time.sleep(.1)
                    (w/'holdpoll').unlink()
                start=time.monotonic()
                question='LIST Ctrl-] R retry/S skip'
                t.expect(question,120)
                if mode=='stall' and keys:
                    raw_action(keys)
                    t.expect(question,120)
                time.sleep(max(0,5-(time.monotonic()-start)))
                assert out.read_bytes()==before
                (w/'stall').unlink()
                raw_action('R')
                before+=b'Z'
                if mode=='burst':
                    t.expect(r'\*',150)
                    t.expect('RS',30)
                    assert t.data[start_pip:].count(question.encode())==1
                    line('.txt=multi.txt')
                    t.expect(r'\*',120)
                    send('\r')
                    trace=(w/'overrun').read_text()
                    assert 'SIO 03' in trace
                    print(trace.strip())
                t.expect(prompt,150)
                if mode=='burst':
                    assert 'mask=04 before=06 after=02' in (w/'ack').read_text()
                    print('PREPROMPT RS PRESERVED')
                assert out.read_bytes()==before
                print('STALL VERIFIED',repr(keys),'output',repr(before[len(initial):]))
            if with_ctc:test('ticks','PASS')
            if mode=='burst':
                # Present a wrong status signature with TX ready after binding.
                (w/'blocked').unlink()
                (w/'mismatch').touch()
                (w/'stall').touch()
                t.type_command('dripip lst:=letter.txt')
                t.expect(question,150)
                assert (w/'blocked').exists() and out.read_bytes()==before
                (w/'stall').unlink()
                raw_action('R')
                t.expect(prompt,150)
                assert out.read_bytes()==before+b'Z'
                (w/'after.img').write_bytes((w/'session.ide').read_bytes()[1024:])
                cpm('cpmcp','after.img','0:rs.txt','back-rs.txt')
                assert (w/'back-rs.txt').read_bytes()==(w/'multi.txt').read_bytes()
                print('POST-BIND REFUSAL AND RETRY VERIFIED')
        test('ver /v','BetterCP/M Banked')
        assert b'BAD INT' not in t.data
        print('FAULT CHECK PASS',mode)
        sys.exit(0)
    load('time')
    test('sample',' seconds')
    if rc:
        load('ctch')
        test('ticks','PASS')
    if not rc or serial:
        port='siob' if serial else 'port'
        load(port)
        if serial:
            test('dvr a','LIST route refused')
            before=(w/'channel-b.bin').read_bytes() if (w/'channel-b.bin').exists() else b''
        else:
            test('dvr a','LIST route updated')
            test('write',' done')
        test('dvr b','LIST route updated')
        test('write',' done')
        if serial:test('ticks','PASS')
        test('dripip lst:=multi.txt')
        test('rsx unload '+port,'RSX rejected')
        test('dvr x','LIST route updated')
        unload(port)
        path=w/('channel-b.bin' if serial else 'auxiliaryout.txt')
        if not serial:
            before=b''
            assert (w/'printer.txt').read_bytes()==b'Aa'
        assert path.read_bytes()==before+b'AaABCDEFGHIJKLMNOP',path.read_bytes()
        print('EXACT OUTPUT VERIFIED',port)
    test('get note.txt','LOADED')
    test('get note.txt','LOADED')
    test('ver /v','BetterCP/M Banked')
    if rc:
        test('ticks','PASS')
        unload('ctch')
        test('ticks','FAIL')
        print('CTC RESULT',mode,15 if serial else 10,'requests')
    unload('time')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('DRIVERS VERIFIED')
finally:
    t.close()
