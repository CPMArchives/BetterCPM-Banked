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
for name,seq in [('normal',[(2,2),(10,0)]),('delay',[(2,2),(12,0)]),('retry',[(1,1),(12,0)]),('late',[(1,1),(13,0)]),('gone',[(1,1),(15,0)]),('check',[(20,1)]),('finish',[(7,3),(20,1)])]:
    probe(name,seq)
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
file('stream.sub','XSUB\r\nDRIED XB.TXT\r\nIHELLO^L^Z\r\nE\r\nDRIPIP LST:=XB.TXT\r\nDRIPIP XBCOPY.TXT=XB.TXT\r\n')
file('job.sub','DRIPIP BATCH.TXT=NOTE.TXT\r\n')
put('echot.com',asm('echot',256,"""        LD E,35
        LD C,2
        CALL 5
        LD C,1
        CALL 5
        LD E,89
        LD C,2
        JP 5"""))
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
if 'ahead' in sys.argv:
    put('ahead.com',asm('ahead',256,"""        LD HL,(1)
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
        LD C,1
        CALL 5
        CP 97
        LD DE,KEPT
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
    def write(pair):
        out=test('write',' done')
        assert out.startswith(pair+' done'),repr(out)
    def block(name):
        out=test('rsx unload '+name,'RSX rejected')
        assert 'RSX updated' not in out
    def ok(cmd):test(cmd,'Accepted')
    if 'batch' in sys.argv:
        if not stock:
            load('both')
            route('first',1)
            test('list')
            test('delay','PASS')
        out=test('submit stream')
        assert 'XBCOPY' in out and 'R/A?' not in out
        big()
        print('COMPLETE')
        sys.exit(0)
    def dialog(cmd,events):
        i=len(t.data)
        t.type_command(cmd)
        for rx,answer in events:
            t.expect(rx,90 if rc else 5)
            if cmd.startswith(('driddt','dried')):
                for ch in answer:
                    send(ch)
                    if ch.isprintable():t.expect(re.escape(ch),15)
            elif cmd=='echot' and len(answer)>1:
                send(answer[0])
                time.sleep(.15)
                send(answer[1:])
            else:
                send(answer)
        t.expect(prompt,100 if rc else 5)
        out=t.data[i:].decode('latin1').split('\r\n',1)[-1]
        print(cmd,repr(out[-240:]),flush=True)
        return out
    if 'ahead' in sys.argv:
        load('both')
        route('first',1)
        test('list')
        test('delay','PASS')
        assert 'KEY KEPT' in dialog('ahead',[('#','a')])
        test('gone','PASS')
        assert 'EARLY ABORT' in dialog('ahead',[('#','a')])
        print('COUNTEREXAMPLE CONFIRMED')
        sys.exit(0)
    if 'next' in sys.argv:
        load('both')
        route('first',1)
        test('list')
        test('late','PASS')
        assert 'INTERCEPTED' in dialog('hook',[(r'C/A\?','a')])
        assert dialog('dripip lst:=letter.txt',[(r'C/A\?','c')]).startswith('C/A?QZ')
        test('normal','PASS')
        test('screen')
        route('clear',0)
        unload('both')
        big()
        print('COMPLETE')
        sys.exit(0)
    def suite(tag):
        print('SUITE',tag)

        test('dripip lst:=note.txt')
        test('dripip '+tag+'.txt=note.txt')
        test('dridump note.txt')
        test('driasm tiny')
        dialog('driddt',[(r'\n-', 'd100,10f\r'),(r'\n-','g0\r')])
        dialog('dried '+tag+'.doc',[(r'\*','i\r'),('1:','HELLO\r'),('2:','\x1a'),(r'\*','e\r')])
    def unused():
        test('list')
        assert test('write').startswith(' done')
        test('screen')
    if stock:
        unused()
        suite('stock')
    else:
        load('both')
        unused()
        suite('free')
        route('first',1)
        test('list')
        suite('bound')
        test('delay','PASS')
        test('dripip lst:=note.txt')
        test('retry','PASS')
        dialog('dripip lst:=note.txt',[(r'R/A\?','r')]*3)
        test('late','PASS')
        dialog('dripip lst:=letter.txt',[(r'C/A\?','c')])
        test('check','PASS')
        test('gone','PASS')
        dialog('echot',[('#','\x10X'),(r'RE/A\?','e')])
        dialog('hook',[(r'R/A\?','a')])
        test('late','PASS')
        dialog('hook',[(r'C/A\?','a')])
        route('clear',-1)
        block('both')
        test('finish','PASS')
        test('normal','PASS')
        test('screen')
        route('clear',0)
        unload('both')
    test('submit job')
    big()
    test('stat mem','MMS 1.0 active' if mms else 'KiB')
    print('COMPLETE')
finally:
    (w/'raw').write_bytes(t.data)
    t.close()
