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
b=P/'runs'/f'{plat}-{k}'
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
for key in ['common','bridge','mms-fixed','bios','system','verify']:
    assert baseline['components'].get(key)==meta['components'].get(key),key
assert baseline['rsx']==meta['rsx']
reg=meta['components']['driver-register']
sym=reg['symbols']
print('register bytes',reg['size'],'end',hex(sym['ENDREG']),'leaf bytes',meta['rsx']['resident'])
sys.path.insert(0,str(R/'sdk/banked'))
import leaf
def query(name,svc,op=0):
    source=(R/'sdk/banked/client.mac').read_text().replace('TICK',svc.ljust(4)).replace('LD E,1',f'LD E,{op}')
    put(name+'.com',assemble(w,'z80asm',name,source,256)[0])
# Test-only observer of the provisional claim and callback counts.
observe=asm('watch',0,f"""        LD HL,52
        LD HL,{sym['LEASE']}
        LD D,0
        ADD HL,DE
        LD L,(HL)
        LD H,0
        RET""")
put('watch.rsx',leaf.package('WATCH','TEST',observe,1))
for op,name in enumerate(('lease','starts','aborts','mock')):
    query(name,'TEST',op)
for name in ('rtc','sio','ctc','fail','twin','late'):
    query('q'+name,name.upper())
def driver(name,cls,base,n,mask,cap,init,undo='        RET',ver=1):
    body=f"""        JR PUBLIC
        DB 'DR',{ver},{cls},{base},{n},{mask},{cap}
        JR INIT
        NOP
        JR UNDO
        NOP
PUBLIC: LD HL,436
        LD L,(HL)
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
clock=driver('rtc',*rtc,(P/'rtc.inc').read_text() if rc else yes)
driver('twin',*rtc,yes)
driver('sio',*sio,'        LD A,3\n        RET')
driver('late',*sio,yes)
driver('ctc',*ctc,(P/'ctc.inc').read_text() if rc else '        LD A,5\n        RET')
driver('bad',*sio,yes,ver=2)
driver('wrap',2,254,4,3,3,yes)
driver('port',2,128,4,3,3,yes)
for name,value in [('fail',0),('mask',4)]:
    driver(name,*sio,f"""        LD A,77
        LD ({sym['MOCK']}),A
        LD A,{value}
        RET""",f"""        LD A,({sym['MOCK']})
        CP 77
        RET NZ
        XOR A
        LD ({sym['MOCK']}),A
        RET""")
other=leaf.package('OTHER','OTHR',asm('other',0,'        LD HL,52\n        RET'),1)
put('mixed.rsg',leaf.group([bytes(other),bytes(clock)]))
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
    def load(name,accept=True):
        test('rsx load '+name,'RSX updated' if accept else 'RSX rejected')
    def check(name,value):
        test(name,f'{value:02X} counter')
    load('watch')
    if absent:
        for unit in ['rtc','ctc']:
            load(unit,False)
            test('q'+unit,'Service unavailable')
        check('aborts',2)
        check('lease',0)
        big()
        print('ABSENT COMPLETE')
        sys.exit(0)
    check('starts',0)
    for name in ['bad','wrap','port']:load(name,False)
    test('rsx mixed.rsg','RSX rejected')
    assert 'OTHR' not in test('rsx list','TEST')
    check('starts',0)
    load('rtc')
    check('qrtc',1)
    load('twin',False)
    test('qtwin','Service unavailable')
    check('starts',1)
    load('fail',False)
    test('qfail','Service unavailable')
    load('mask',False)
    check('aborts',2)
    check('mock',0)
    check('lease',0)
    check('qrtc',1)
    load('sio')
    check('qsio',3)
    load('ctc')
    check('qctc',5)
    check('starts',5)
    test('rsx list','CTC')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    test('rsx sio.rsx r','RSX rejected')
    check('qsio',3)
    test('rsx unload SIO','RSX updated')
    test('qsio','Service unavailable')
    load('late')
    check('qlate',1)
    check('starts',6)
    check('qrtc',1)
    check('qctc',5)
    for svc in ('RTC','CTC','LATE','TEST'):
        test('rsx unload '+svc,'RSX updated')
    assert 'RTC ' not in test('rsx list','NDR')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('COMPLETE')
finally:t.close()
