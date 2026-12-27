from pathlib import Path
import subprocess, sys, os, time, json, struct, re, shutil, hashlib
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
assert plat in ('cpmsim','romwbw') and profile in ('62','63','mms','term')
rc=plat=='romwbw'
mms=profile in ('mms','term')
k='63' if mms else profile
b=(P/'term' if profile=='term' else P/'plain' if profile=='63' else P)/f'{plat}-{k}-build'
w=P/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=True)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
def word(x):return struct.pack('<H',x)
raw=bytearray((b/'disk.img').read_bytes())
meta=json.loads((b/'full-map.json').read_text())
assert meta['common']==int(k)*1024+256
print('baseline',hashlib.sha256(raw).hexdigest(),'common',meta['common'],'ccp',meta['shell'])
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
def switch(n):
    if rc:return f'        LD A,{n}\n        OUT (120),A\n        INC A\n        OUT (121),A\n'
    return f'        LD A,{n}\n        OUT (21),A\n'
home=switch(50 if rc else 0)
back=switch(52 if rc else 1)
image=raw[32640:]
vec=dict(OLDST=0x606,OLDIN=0x609,OLDW=0x4c03,OLDA=0x4c0f)
def target(v):
    assert image[v]==195
    return int.from_bytes(image[v+1:v+3],'little')
defs=''.join(f'{n} EQU {target(v)}\n' for n,v in vec.items())
preserve='preserve' in sys.argv
look='look' in sys.argv or preserve
guard='guard' in sys.argv or look
extra='extra' in sys.argv or guard
assert image[0x6170:0x6179]==bytes.fromhex('cd0606b7282bcd0906')
source=(P/'filter.mac').read_text()
if extra:
    source=source.replace('        POP HL\n        JP OLDIN','        LD A,29\n        JR EXIT')
    if not look:source+=''.join('STUB'+key+': JP '+key+'\n' for key in ['STATUS','INPUT','WARM','ABORT'])
if guard:
    source+='''BREAKST: LD A,(LEFT)
        OR A
        JP Z,OLDST
        XOR A
        RET
'''
if look:
    assert image[0x6179:0x617b]==b'\xfe\x03' and image[0x61a1]==193
    source=source.replace('        ORG 077B0H','''PREFETCH: PUSH HL
        LD HL,NEXT+1
        LD (HL),0
        CALL INPUT
        JP INSPECT
        ORG 077B0H''')
    source+='''INSPECT: BIT 6,(HL)
        JR Z,ORDINARY
        DEC HL
        DEC (HL)
        INC HL
        INC HL
        INC (HL)
        POP HL
        JP 061A1H
ORDINARY: POP HL
        JP 06179H
'''
if preserve:
    # With filtering disabled the original input handler can destroy HL.
    source=source.replace('        CALL INPUT\n        JP INSPECT','        PUSH HL\n        CALL INPUT\n        JP INSPECT').replace('INSPECT: BIT 6,(HL)','INSPECT: POP HL\n        BIT 6,(HL)')
code,l=assemble(w,'z80asm','filter',defs+'        ASEG\n        ORG 05800H\n'+source+'        END\n',0x5800)
print(len(code),l,defs)
a=0x77b0-0x5800
assert len(code)<=a+80 and len(set(code[128:a]))==1 and l["RESET"]+11<=0x5880
assert meta['components']['recovery']['log_bytes']<=688
assert meta['components']['saved-map']['size']<=176
assert meta['components']['install']['address']==0x5800
chunks=[(0x5800,128),(0x77b0,80),(0x74a0,96),(0x7eb0,80)]
def copyin():
    return ''.join(f'        LD DE,{v}\n        LD BC,{size}\n        LDIR\n' for v,size in chunks)
print("filter",len(code)-a, "tail")
q=["`1234567890-=","qwertyuiop[]\\","asdfghjkl;'","zxcvbnm,./",
   "~!@#$%^&*()_+","QWERTYUIOP{}|",'ASDFGHJKL:"','ZXCVBNM<>?']
d=["`1234567890[]","',.pyfgcrl/=\\","aoeuidhtns-",";qjkxbmwvz",
   "~!@#$%^&*(){}",'"<>PYFGCRL?+|','AOEUIDHTNS_',':QJKXBMWVZ']
src=' '+''.join(q); dst=' '+''.join(d)
assert sorted(src)==sorted(dst)==list(map(chr,range(32,127)))
dv=str.maketrans(src,dst); rev=str.maketrans(dst,src)
mac={'~':'ver','!':'ver\r','@':'@','#':'%','%':'#','^':'ABC','&':'one\rtwo\r','*':'ZZZZ'}
def pack(layout,macros):
    entries=bytearray(range(32,127)); pool=bytearray()
    if layout=='D': entries=bytearray(entries.decode().translate(dv).encode())
    if layout=='R': entries[96-32]=ord('x')
    for key,s in macros.items():
        assert 32<=ord(key)<127 and len(s)>0
        if len(pool)+1+len(s)>75:raise ValueError('pool full')
        entries[ord(key)-32]=128+len(pool)
        pool+=bytes([len(s)])+s.encode('ascii')
    return code[:128]+code[a:].ljust(80,b'\0')+entries+layout.encode()+pool.ljust(79,b'\0')+b'\1'
sets={'Q':('Q',{}),'D':('D',{}),'R':('R',{}),'M':('Q',mac),'B':('R',mac),'X':('D',dict(mac,j='hello')),'L':('Q',{'~':'A'*73+'\r'})}
try:pack('Q',{'~':'A'*75})
except ValueError:print('75 body refused')
else:raise AssertionError
def db(data):return ''.join('        DB '+','.join(map(str,data[i:i+16]))+'\n' for i in range(0,len(data),16))
def hooks(on):
    pre=f'        LD HL,{l["BREAKST"] if on else 0x606}\n        LD (06171H),HL\n' if guard else ''
    if look:
        pre+=f'        LD A,{195 if on else 205}\n        LD (06176H),A\n        LD HL,{l["PREFETCH"] if on else 0x609}\n        LD (06177H),HL\n'
    return pre+''.join(f'        LD HL,{l[("STUB" if extra and not look else "")+key] if on else target(v)}\n        LD ({v+1}),HL\n' for v,key in zip(vec.values(),['STATUS','INPUT','WARM','ABORT']))
def com(name,body):
    payload=asm(name,0x9100,body)
    assert len(payload)<0x6000
    put(name+'.com',bytes.fromhex('210f0111009101')+word(len(payload))+bytes.fromhex('edb0c3009100')+payload)
body='''        DI
        LD SP,0F700H
        LD A,(082H)
        CP '/'
        JP Z,SHOW
        CP 'U'
        JP Z,UNLOAD
'''
for key in sets:
    body+=f"        LD HL,SET{key}\n        CP '{key}'\n        JP Z,INSTALL\n"
body+='''        LD DE,BAD
        JP PRINT
INSTALL:
'''+home+copyin()+hooks(True)+'''        JP OK
UNLOAD:
'''+home+hooks(False)+"        LD HL,ORIGINAL\n"+copyin()+'''OK:
'''+back+'''        LD DE,GOOD
PRINT:  LD C,9
        CALL 5
        JP 0
BAD:    DB 'Rejected',13,10,'$'
GOOD:   DB 'Changed',13,10,'$'
'''
body+='ORIGINAL:\n'+db(image[0x5800:0x5880]+bytes(256))
for key,pair in sets.items():body+='SET'+key+':\n'+db(pack(*pair))
viewer=P/'viewer.py'
if viewer.exists():exec(viewer.read_text())
else:body+='SHOW:   JP 0\n'
com('kbd',body)
probe=(P/'probe.mac').read_text()
if 'extra' in sys.argv or 'boundary' in sys.argv:
    probe=probe.replace("        CP 'E'", "        CP 'U'\n        JP Z,REMOVE\n        CP 'E'")
    remove=asm('remove',0x9100,'        DI\n'+home+hooks(False)+"        LD HL,BACKUP\n"+copyin()+back+"        JP 0\nBACKUP:\n"+db(image[0x5800:0x5880]+bytes(256)))
    probe+='''REMOVE: CALL GET
        CALL HEX
        LD HL,REST
        LD DE,09100H
        LD BC,'''+str(len(remove))+'''
        LDIR
        JP 09100H
REST:
'''+db(remove)
put('key.com',asm('key',256,probe))
if 'race' in sys.argv or 'boundary' in sys.argv:
    put('watch.com',asm('watch',256,'''        LD DE,MSG
        LD C,9
        CALL 5
POLL:   LD C,11
        CALL 5
        OR A
        JR Z,POLL
        LD E,46
        LD C,2
        CALL 5
        JP 0
MSG:    DB 'WATCH READY$'
'''))
if 'raw' in sys.argv:exec((P/'wire.py').read_text())
root=Path(os.environ.get('KBD_LAB',R.parent/'PlatformLab')).resolve()
if rc:
    data=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(data)+data)
    sim=root/'RC2014/rc2014-usb'
    rom=root/'RC2014'/'RCZ80_std.rom'
    digest=hashlib.sha256(rom.read_bytes()).hexdigest()
    assert digest=='d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
    print('ROM',digest)
    cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','session.ide']
else:
    (w/'disks/images').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=root/'Banked-linear/cpmsim'
    cmd=[str(sim)]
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
    test('stat mem','bytes')
    if mms and not rc:test('mmsfree','Free bytes')
    big()
    t.type_command('key');t.expect('KEY READY',35);send(b'\n')
    print('unfiltered LF',t.expect(':0D' if rc else ':0A',5))
    send(b'\x1a');t.expect(prompt,35)
    test('kbd b','Changed')
    big()
    send('~');t.expect('ver');send('\r');t.expect('BetterCP/M');t.expect(prompt)
    choices=['boundary','race','raw','edges','extra','view']
    task=next((key for key in choices if key in sys.argv),'cases')
    exec((P/('views.py' if task=='view' else task+'.py')).read_text())
    test('kbd u','Changed')
    big()
    print('COMPLETE')
finally:t.close()
