from pathlib import Path
import subprocess, sys, os, time, json, struct, shutil, hashlib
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
for key in ['common','bridge','mms-fixed','system']:
    assert baseline['components'].get(key)==meta['components'].get(key),key
assert baseline['rsx']==meta['rsx']
reg=meta['components']['driver-register']
sym=reg['symbols']
print('register bytes',reg['size'],'end',hex(sym['ENDREG']),'leaf bytes',meta['rsx']['resident'])
sys.path.insert(0,str(R/'sdk/banked'))
import leaf
unit=meta['components']['policy']['unit']
for key in ('guard','gateway','aliases','policy','printer','driver-register'):
    print(key,meta['components'][key]['size'])
def driver(name,cls,base,n,mask,cap,init,undo='        RET',ver=1):
    body=f"""        JR PUBLIC
        DB 'DR',{ver},{cls},{base},{n},{mask},{cap}
        JR INIT
        NOP
        JR UNDO
        NOP
PUBLIC: LD HL,436
        LD A,({unit})
        ADD A,E
        LD L,A
        LD H,0
        RET
UNDO:
{undo}
INIT:   LD A,({sym['LEASE']})
        CP {base}
        JR NZ,FAILED
{init}
FAILED: XOR A
        RET"""
    mod=leaf.package(name.upper(),name.upper(),asm(name,0,body),17,large=True,caps=0xdaad)
    put(name+'.rsx',mod)
    return mod
rtc=(1,192,1,1,1)
sio=(2,160,4,3,3)
ctc=(3,136,4,15,4)
yes='        LD A,1\n        RET'
driver('tcap',*rtc,yes)
driver('one',*rtc,yes)
driver('two',1,193,1,1,1,yes)
driver('both',*sio,'        LD A,3\n        RET')
driver('half',*sio,yes)
driver('tick',*ctc,'        LD A,15\n        RET')
if 'graph' in sys.argv[3:]:
    put('user.rsx',leaf.package('USER','USER',bytes([33,44,0,201]),1,imports=[('BOTH',1,0,0)]))
commands=list(enumerate(('clear','first','second','printer','auto','prefer','other','off','clock','invalid')))
commands.extend([(16,'idledev'),(17,'pending'),(18,'armed'),(20,'irq'),(22,'bothset')])
ops=[('namea',10,'HARDCPYA'),('nameb',11,'HARDCPYA'),('resolve',12,'HARDCPYA'),('attach',13,'HARDCPYA'),('extra',11,'TERMINAL'),('useextra',13,'TERMINAL'),('third',10,'THIRDDEV'),('badname',10,'NUMBER01'),('missing',12,'NORESULT')]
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
put('iobytest.com',asm('iobytest',256,"""        LD A,129
        LD (3),A
        LD C,97
        LD HL,(1)
        LD DE,12
        ADD HL,DE
        CALL GO
        LD A,65
        LD (3),A
        JP 0
GO:     JP (HL)"""))
for sub,name in enumerate(('hold','dropref','queue','deliver','submitio','finishio'),3):
    put(name+'.com',asm(name,256,f"""
        LD BC,{sub*256+240}
        LD DE,0200H
        CALL 5
        OR A
        LD DE,GOOD
        JR Z,SHOW
        LD DE,BAD
SHOW:   LD C,9
        JP 5
GOOD:   DB 'Accepted',13,10,'$'
BAD:    DB 'Declined',13,10,'$'
        DS 0200H-$,0
        DB 15,0
        DS 126,0"""))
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
    print(repr(text[-280:]),flush=True)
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
    def write(pair):
        out=test('write',' done')
        assert out.startswith(pair+' done'),repr(out)
    def block(name):
        out=test('rsx unload '+name,'RSX rejected')
        assert 'RSX updated' not in out
    def ok(cmd):test(cmd,'Accepted')
    test('rsx load tcap','RSX rejected')
    if 'graph' in sys.argv[3:]:
        test('rsx load user','RSX rejected')
        load('both')
        load('user')
        block('both')
        route('first',1)
        test('list')
        write('Bb')
        unload('user')
        block('both')
        write('Bb')
        test('screen')
        route('clear',0)
        unload('both')
        load('one')
        route('auto',1)
        route('prefer',1)
        load('two')
        route('clock',1)
        block('one')
        route('auto',3)
        unload('one')
        route('clock',2)
        block('two')
        route('off',5)
        unload('two')
        big()
        test('stat mem','MMS 1.0 active' if mms else 'KiB')
        print('COMPLETE')
        sys.exit(0)
    if 'isolated' in sys.argv[3:]:
        for start,finish in [('hold','dropref'),('queue','deliver'),('submitio','finishio')]:
            load('tick')
            ok(start)
            block('tick')
            ok(finish)
            unload('tick')
        load('both')
        route('nameb',2)
        route('attach',4)
        test('list')
        write('Cc')
        test('screen')
        block('both')
        route('clear',0)
        unload('both')
        load('one')
        route('auto',1)
        ok('hold')
        load('two')
        route('clock',3)
        block('one')
        unload('two')
        route('clock',1)
        ok('dropref')
        block('one')
        route('off',5)
        unload('one')
        big()
        test('stat mem','MMS 1.0 active' if mms else 'KiB')
        print('COMPLETE')
        sys.exit(0)
    route('prefer',4)
    load('two')
    route('clock',4)
    unload('two')
    route('auto',0)
    load('one')
    route('clock',1)
    block('one')
    route('clock',1)
    route('prefer',1)
    load('two')
    block('one')
    unload('two')
    route('clock',1)
    route('off',5)
    unload('one')
    load('both')
    route('second',2)
    test('list')
    write('Cc')
    block('both')
    write('Cc')
    route('namea',1)
    route('attach',4)
    write('Bb')
    block('both')
    route('nameb',2)
    write('Cc')
    test('screen')
    write('Aa')
    assert test('iobytest').startswith('c')
    block('both')
    test('list')
    write('Cc')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    test('screen')
    route('clear',0)
    route('pending',1)
    block('both')
    route('idledev',0)
    route('resolve',2)
    unload('both')
    route('resolve',-1)
    load('tick')
    route('bothset',6)
    block('tick')
    route('irq',4)
    block('tick')
    route('armed',2)
    block('tick')
    ok('submitio')
    ok('finishio')
    block('tick')
    route('idledev',0)
    unload('tick')
    load('tick')
    ok('hold')
    ok('hold')
    block('tick')
    ok('dropref')
    block('tick')
    ok('dropref')
    test('dropref','Declined')
    ok('queue')
    block('tick')
    ok('deliver')
    ok('submitio')
    block('tick')
    ok('finishio')
    unload('tick')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('COMPLETE')
finally:t.close()
