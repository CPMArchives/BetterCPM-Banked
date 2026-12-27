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
{(P/'device.inc').read_text()}"""
    mod=leaf.package(name.upper(),name.upper(),asm(name,0,body),17,large=True,caps=0xdaad)
    put(name+'.rsx',mod)
    return mod
rtc=(1,192,1,1,1)
sio=(2,160,4,3,3)
ctc=(3,136,4,15,4)
yes='        LD A,1\n        RET'
driver('tcap',*rtc,yes)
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
probe('offline',[('S',0)])
probe('ready',[('S',255)])
probe('normal',[(10,0),('S',255),('S',255),(20,0),(21,0)])
probe('checkio',[(20,2),(21,2),(5,3)])
payload=[0,9,14,21,128,255]
probe('binary',[(10,0)]+[((b,),b) for b in payload]+[(20,len(payload))])
probe('busy',[(11,0),('S',0),(0,0),(8,1),(6,1),(1,1),(8,6),(6,3),(2,2),(8,7),(6,8),(3,3),(8,7),(6,8),(4,4),(8,8),(6,4),(20,0)])
probe('retry',[(1,1),(12,0),('S',255),(8,3),(6,3),(21,3),(20,1)])
probe('gone',[(15,0),('S',0),(8,4),(6,1),(20,0)])
probe('late',[(13,0),(8,6),(6,3),(20,1),('S',0),(8,2),(21,1)])
probe('finish',[(7,3),(6,2),(20,1),(21,1),(7,4),('S',255)])
probe('unknown',[(14,0),(8,5),(8,2),(21,1),(7,3),(20,1)])
probe('async',[(0,0),(13,0),(8,2),(6,1),(7,2),(7,2),(7,2),(7,3),(20,1),(21,1)])
# Same BDOS entry and driver for one and eight busy probes per call.
put('bench.com',asm('bench',256,"""
        LD E,11
        CALL REQ
        LD B,3
ROUND:  PUSH BC
        LD E,0
        CALL REQ
        LD A,1
        CALL GROUP
        LD E,2
        CALL REQ
        LD A,7
        CALL GROUP
        POP BC
        DJNZ ROUND
        LD DE,OK
        JR SAY
GROUP:  LD (WANT),A
        LD DE,START
        CALL SAY
        LD B,128
AGAIN:  PUSH BC
        LD E,8
        CALL REQ
        LD A,(WANT)
        CP L
        JP NZ,FAIL
        POP BC
        DJNZ AGAIN
        LD DE,STOP
SAY:    LD C,9
        JP 5
REQ:    LD D,091H
        LD BC,045B5H
        CALL 5
        OR A
        RET Z
FAIL:   JP 0
START:  DB 'BEGIN!$'
STOP:   DB 'END!$'
OK:     DB 'BENCH PASS',13,10,'$'
WANT:   DB 0"""))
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
    def check(name,output=''):
        assert test(name,' PASS').startswith(output+' PASS')
    check('ready')
    test('list')
    check('offline')
    load('both')
    route('first',1)
    check('normal')
    write('Aa')
    check('checkio')
    check('binary',bytes(payload).decode('latin1'))
    check('busy')
    t.type_command('bench')
    for i in range(3):
        for polls in (1,8):
            t.expect('BEGIN!',100)
            start=time.perf_counter()
            t.expect('END!',100)
            print('TIMING',polls,128,round(1000*(time.perf_counter()-start),3))
    t.expect('BENCH PASS',50)
    t.expect(prompt,50)
    check('retry','A')
    check('gone')
    check('late')
    route('clear',-1)
    block('both')
    check('finish','A')
    check('unknown','A')
    check('async','A')
    test('screen')
    route('clear',0)
    unload('both')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('COMPLETE')
finally:t.close()
