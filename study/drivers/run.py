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
b=P/f'{plat}-{k}-build'
w=P/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=False)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
def word(x):return struct.pack('<H',x)
raw=bytearray((b/'disk.img').read_bytes())
meta=json.loads((b/'full-map.json').read_text())
assert meta['common']==int(k)*1024+256
print('baseline',hashlib.sha256(raw).hexdigest(),'common',meta['common'])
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

d=memoryview(raw)[32640:]
def u(i):return int.from_bytes(d[i:i+2],'little')
assert d[0x60f]==195 and d[0x612]==195
old=u(0x610)
i=bytes(d[0x6d98:0x6df4]).index(bytes.fromhex('3e11cd'))+0x6d98
route=u(i+3)
assert d[route]==0x32
gate=meta['rsx']['timing']['GATE0']
stride=4 if mms and not rc else 7
assert meta['rsx']['projection']==0x7400
assert meta['components']['system']['size']<=0x410 and meta['components']['bios']['size']<=0x1c4
def patch(addr,limit,body):
    data=asm('hook'+str(addr),addr,body)
    assert addr+len(data)<=limit and not any(d[addr:addr+len(data)])
    d[addr:addr+len(data)]=data
    print('hook',hex(addr),len(data))
# Search the live directory for LPTX v1, including holes after retirement.
patch(0x7c4,0x800,f"""
        PUSH BC
        PUSH DE
        PUSH HL
        LD HL,0741AH
        LD B,7
NEXT:   PUSH HL
        LD DE,NAME
        LD C,5
CMP:    LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC HL
        INC DE
        DEC C
        JR NZ,CMP
        POP HL
        JP 0510H
MISS:   POP HL
        LD DE,18
        ADD HL,DE
        DJNZ NEXT
        POP HL
        POP DE
        POP BC
        JP {old}
NAME:   DB 'LPTX',1""")
patch(0x510,0x540,f"""
        LD DE,6
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        ADD HL,DE
        LD DE,{(gate+15+stride)&65535}
        LD B,0
LOOP:   INC B
        OR A
        SBC HL,DE
        JR Z,FOUND
        LD DE,{stride}
        LD A,B
        CP 7
        JR C,LOOP
        POP HL
        POP DE
        POP BC
        RET
FOUND:  LD A,B
        POP HL
        POP DE
        POP BC
        LD B,A
        LD E,C
        LD A,4
        JP {route}""")
d[0x610:0x612]=word(0x7c4)
from relink import relink
relink(b,w,P,raw,meta)
(w/'boot.img').write_bytes(raw)
tx="""        LD B,0
WAITTX: IN A,(080H)
        AND 2
        JR NZ,READY
        DJNZ WAITTX
        RET
READY:  LD A,E
        OUT (081H),A""" if rc else """        LD A,E
        OUT (1),A"""
body="""        LD HL,52
        LD A,E
        OR A
        JR Z,QUERY
        INC (HL)
        LD A,(HL)
        ADD A,E
        LD E,A
"""+tx+"""
QUERY:  LD L,(HL)
        LD H,0
        RET"""
for name,svc in [('probe','LPTX'),('other','OTHR')]:
    (w/'leaf.bin').write_bytes(asm('outdev',0,body))
    subprocess.run([sys.executable,R/'sdk/banked/leaf.py','pack',name.upper(),svc,'leaf.bin',name+'.rsx','--fixup','1'],cwd=w,check=True)
    put(name+'.rsx',(w/(name+'.rsx')).read_bytes())
client=(R/'sdk/banked/client.mac').read_text().replace('TICK','LPTX').replace('LD E,1','LD E,0')
put('count.com',assemble(w,'z80asm','count',client,256)[0])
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
root=Path(os.environ.get('DRIVER_LAB',R.parent/'PlatformLab')).resolve()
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
    if rc and profile=='mms':
        test('assign m:=md0:','M:=MD0:0')
        test('assign m:=')
        test('mmsinit','MMS active')
    test('stat mem','MMS 1.0 active' if profile=='mms' else 'KiB')
    big()
    test('count','unavailable')
    test('write','Aa done')
    test('rsx load other','RSX updated')
    test('rsx load probe','RSX updated')
    test('rsx load probe','RSX rejected')
    test('rsx list','LPTX')
    test('write','Bc done')
    test('count','02 counter')
    big()
    test('rsx unload OTHR','RSX updated')
    test('rsx probe.rsx r','RSX updated')
    test('write','De done')
    test('count','04 counter')
    # OTHR, LPTX and the first replacement consumed three of seven slots.
    for _ in range(4):
        test('rsx probe.rsx r','RSX updated')
    test('rsx probe.rsx r','RSX rejected')
    test('write','Fg done')
    test('count','06 counter')
    test('stat mem','MMS 1.0 active' if profile=='mms' else 'KiB')
    test('rsx unload LPTX','RSX updated')
    test('count','unavailable')
    test('write','Aa done')
    test('rsx load probe','RSX rejected')
    test('write','Aa done')
    big()
    test('stat mem','MMS 1.0 active' if profile=='mms' else 'KiB')
    print('COMPLETE')
finally:t.close()
