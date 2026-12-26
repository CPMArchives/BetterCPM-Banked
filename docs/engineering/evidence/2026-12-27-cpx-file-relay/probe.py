"""Run only on newly built disposable integration media and matched emulators."""
from pathlib import Path
import subprocess, sys, os, time, json, struct, re, shutil, hashlib
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'source/tools'))
from check_banked_calls import assemble
from build_cpx_module import relocation_offsets
from banked_mms import system_commands, module
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header
from romwbw_media import DISKDEFS
plat,profile,option=sys.argv[1:4]
rc=plat=='romwbw'
mms=profile=='mms'
k='63' if mms else profile
seven=option=='seven'
B=option in ('B','seven')
assert not (rc and B and not mms and not seven)
assert not (mms and seven)
b=(P/'plain' if profile=='63' else P)/f'{plat}-{k}-build'
w=P/'phasec'/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=True)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
def relocate(name,base):
    prefix=P/'source/build/cpx'/name
    code=bytearray(prefix.with_suffix('.bin').read_bytes())
    for n in relocation_offsets(code,Path(str(prefix)+'-alt.bin').read_bytes(),257):
        val=int.from_bytes(code[n:n+2],'little')+base-32768
        struct.pack_into('<H',code,n,val)
    return code
def word(x):return struct.pack('<H',x)
raw=bytearray((b/'disk.img').read_bytes())
held='held' in sys.argv
if held:
    import zipfile
    z=zipfile.ZipFile(next((P.parent/'HeldCPMSim13').glob('*.zip')))
    raw=bytearray(z.read(next(n for n in z.namelist() if n.endswith('/factory/'+profile+'/drivea.dsk'))))
print('initial',hashlib.sha256(raw).hexdigest())
meta=json.loads((b/'full-map.json').read_text())
assert meta['common']==int(k)*1024+256
cc=raw.index(b'BCP1')-9
ccp=raw[cc:cc+8704]
assert ccp[0x1582:0x158a]==bytes.fromhex('0000903300000000')
assert ccp[0xf5e:0xf61]==bytes.fromhex('2a8618')
assert meta['shell']['used']==8694
print('CCP',len(ccp),'used',meta['shell']['used'],'TPA',meta['common']-256)
if mms:
    row=meta['components']['mms-fixed']; i=32768+row['offset']
    kernel=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
    assert raw[i:i+512]==kernel.ljust(512,b'Z') and len(kernel)<=512
    print('resident',len(kernel),'slot 512',row['sha256'])
if not rc and B and not mms:
    assert raw[:128].count(b'\x3e\x0c\xd3\x14')==1
    raw[:128]=raw[:128].replace(b'\x3e\x0c\xd3\x14',b'\x3e\x0d\xd3\x14')
(w/'diskdefs').write_text(DISKDEFS)
(w/'boot.img').write_bytes(raw)
def cpm(tool,*args):subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw',*args],cwd=w,check=True)
def put(name,data,replace=False):
    (w/name).write_bytes(data)
    if replace:cpm('cpmrm','boot.img','0:'+name)
    cpm('cpmcp','boot.img',name,'0:'+name)
if held:
    for nm in ['big.com','over.com']:
        if (b'\0'+nm.split('.')[0].upper().ljust(8).encode()+b'COM') not in raw[131072:147456]:
            put(nm,(b/nm).read_bytes())
if mms and B:
    def reserve(name,s):
        if name=='load':
            s=s.replace('NOCARRY: LD (METACT),HL','NOCARRY: INC H\n        LD (METACT),HL')
            if not rc:s=s.replace('        LD HL,STUB','''        LD HL,01F20H
        LD B,32
MARK:   LD (HL),255
        INC HL
        DJNZ MARK
        LD HL,STUB''')
        if rc and name=='resident':
            s=s.replace('        LD (HL),3\n        XOR A\n        LD (MP),A','''        LD (HL),3
        LD HL,01F20H
        LD B,32
MARK:   LD (HL),255
        INC HL
        DJNZ MARK
        XOR A
        LD (MP),A''')
        return s
    commands=system_commands(w,rc=rc,transform=reserve)
    put('mmsinit.com',commands['mmsinit.com'],True)
if mms:
    size=(244736 if rc else 121984)-(32768 if B else 0)
    s=(P/'source/src/banked/mms/rc/sweep.mac').read_text()
    s=s.replace('LD DE,3\n','LD DE,%d\n'%(size>>16),1).replace('LD DE,0BC00H','LD DE,%d'%(size&65535),1)
    data=assemble(w,'z80asm','sweep',s,0xc000)[0]
    put('sweep.com',b'\xc3\0\xc0'.ljust(0xbf00,b'\0')+data)
    print('sweep',size)
assert B
payload=b'BEG-' + b'1234567890'*13 + b'-END'
exact=b'0123456789ABCDEF'*8+b'fedcba9876543210'*8
put('exact.txt',exact)
put('relay.txt',payload+b'\x1a')
# Test mirrors only on the explicit layouts above. No user media or host device.
sysbank=(42 if seven else 50) if rc else 0
app=sysbank+(2 if rc else 1)
target=(48 if seven else 36) if rc else (13 if mms else 12)
def switch(n):
    if rc:return f'        LD A,{n}\n        OUT (120),A\n        INC A\n        OUT (121),A\n'
    return f'        LD A,{n}\n        OUT (21),A\n'
home=switch(sysbank)
away=switch(target)
back=switch(app)
if B:
    gate=asm('gate',0x4f00,'''        DW 0,ENTRY,0,0
ENTRY:  DI
        LD (04FFEH),SP
        LD HL,03CF7H
        LD C,B
        INC C
AGAIN:  LD D,(HL)
'''+away+'''        LD (HL),D
        INC HL
        DEC C
        JR Z,READY
'''+home+'''        JR AGAIN
READY:  LD SP,08000H
        CALL 02D5EH
        EX AF,AF'
        LD HL,08000H
        OR A
        SBC HL,SP
        JR Z,BALANCED
        LD C,2
        LD E,'!'
        CALL 04F63H
BALANCED:
'''+home+'''        LD SP,(04FFEH)
        EX AF,AF'
        RET
        DS 04F60H-$,0
BD:     JP 01900H
CALLSYS: DI
        LD (04FFCH),SP
'''+home+'''        LD SP,(04FFEH)
        CALL 5
        DI
        EX AF,AF'
'''+away+'''        EX AF,AF'
        LD SP,(04FFCH)
        RET
        DS 04F90H-$,0
SEND:   LD C,(HL)
'''+home+'''        LD A,C
        LD (DE),A
'''+away+'''        INC HL
        INC DE
        DJNZ SEND
        RET
        DS 04FB0H-$,0
FETCH:
'''+home+'''        LD C,(HL)
'''+away+'''        LD A,C
        LD (DE),A
        INC HL
        INC DE
        DJNZ FETCH
        RET
''')
    assert len(gate)<=0xd0
    relay=asm('relay',0x1900,'''SYS EQU 04F63H
SEND EQU 04F90H
FETCH EQU 04FB0H
FCB EQU 04FD0H
        LD A,C
        CP 2
        JP Z,SYS
        CP 9
        JR Z,PRINT
        CP 14
        JP Z,SYS
        CP 25
        JP Z,SYS
        CP 32
        JP Z,SYS
        CP 31
        JR Z,DPB
        CP 26
        JR Z,DMA
        CP 15
        JR Z,FILE
        CP 16
        JR Z,FILE
        CP 17
        JR Z,FILE
        CP 18
        JR Z,FILE
        CP 20
        JR Z,FILE
        LD E,'!'
        LD C,2
        CALL SYS
        LD A,255
        RET
PRINT:  LD A,(DE)
        CP '$'
        RET Z
        PUSH DE
        LD E,A
        LD C,2
        CALL SYS
        POP DE
        INC DE
        JR PRINT
DPB:    CALL SYS
        LD DE,DPBCOPY
        LD B,15
        CALL FETCH
        LD HL,(DPBCOPY)
        LD DE,64
        OR A
        SBC HL,DE
        LD E,'!'
        JR NZ,REPORT
        LD A,(DPBCOPY+2)
        CP 5
        JR NZ,REPORT
        LD E,'~'
REPORT: LD C,2
        CALL SYS
        LD HL,DPBCOPY
        RET
DMA:    LD (BUF),DE
        LD DE,128
        JP SYS
FILE:   PUSH DE
        PUSH BC
        EX DE,HL
        LD DE,FCB
        LD B,36
        CALL SEND
        POP BC
        PUSH BC
        LD DE,FCB
        CALL SYS
        LD (RESULT),A
        POP BC
        POP DE
        PUSH BC
        LD HL,FCB
        LD B,36
        CALL FETCH
        POP BC
        LD A,(RESULT)
        CP 255
        JR Z,DONE
        LD A,C
        CP 15
        JR Z,DONE
        CP 16
        JR Z,DONE
        CP 20
        JR NZ,COPYREC
        LD A,(RESULT)
        OR A
        JR NZ,DONE
COPYREC: LD HL,128
        LD DE,(BUF)
        LD B,128
        CALL FETCH
DONE:   LD A,C
        CP 16
        JR NZ,RETURN
        LD A,(RESULT)
        CP 255
        LD E,'!'
        JR Z,CLOSED
        LD E,'^'
CLOSED: LD C,2
        CALL SYS
RETURN: LD A,(RESULT)
        LD L,A
        LD H,0
        RET
RESULT: DB 0
BUF:    DW 128
DPBCOPY: DS 15,0
''')
    print('relay',len(relay))
    remote=bytearray(0x7200-0x1800)
    def place(addr,data):remote[addr-0x1800:addr-0x1800+len(data)]=data
    place(0x1900,relay)
    place(0x1886,word(0x5000));place(0x1e00,ccp);place(0x4f00,gate)
    rcp=relocate('rcp',0x5000);rcp[:2]=word(0x7100)
    place(0x5000,rcp);place(0x7100,relocate('hello',0x7100))
    print('gate',len(gate),'image',len(remote),'RCP',len(rcp))
else:
    gate=relocate('hello',0x4f00);remote=b''
body='''        DI
        LD SP,0F700H
'''+home+'''        LD HL,(03384H)
        LD DE,03390H
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD HL,(03382H)
        LD A,H
        OR L
        JP NZ,FAIL
        LD HL,09400H
        LD DE,04F00H
        LD BC,'''+str(len(gate))+'''
        LDIR
'''
if B:
    body+=away+'''        LD HL,09500H
        LD DE,01800H
        LD BC,05A00H
        LDIR
        LD A,0C3H
        LD (5),A
        LD HL,04F60H
        LD (6),HL
'''+home
body+='''        LD HL,04F00H
        LD (03382H),HL
        LD DE,OK
        JR FIN
FAIL:   LD DE,BAD
FIN:
'''+back+'''        LD C,9
        CALL 5
        JP 0
OK:     DB 'PLACED$'
BAD:    DB 'WRONG MAP$'
'''
program=asm('installprobe',0x9100,body)
assert len(program)<0x300
put('place.com',b'\xc3\0\x91'.ljust(0x9000,b'\0')+program.ljust(0x300,b'\0')+gate.ljust(256,b'\0')+remote)
remove=asm('remove',0x9100,'        DI\n'+home+'''        LD HL,0
        LD (03382H),HL
'''+back+'        JP 0')
put('drop.com',b'\xc3\0\x91'.ljust(0x9000,b'\0')+remove)
root=P.parent/'PlatformLab'
if rc:
    data=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(data)+data)
    sim=root/'RC2014/rc2014-usb'
    rom=root/'RC2014'/('RCZ80_7banks.rom' if seven else 'RCZ80_std.rom')
    digest=hashlib.sha256(rom.read_bytes()).hexdigest()
    assert digest==('a19b1fa0c9bb3a7326ec08a5085cf3a7eee56eb57951ae84837fc1b69f5a7f9e' if seven else 'd05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb')
    print('ROM',digest)
    cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','session.ide']
else:
    (w/'disks/images').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=root/'Banked-linear/cpmsim'
    cmd=[str(sim)]
t=Terminal(sim,w,command=cmd)
prompt=r'\rA0[^\r\n]*> (?:_ )?\rA0[^\r\n]*> '
if held:prompt=r'\rA0[^\r\n]*>  \rA0[^\r\n]*> '
def test(command,expected=''):
    print('RUN',command,flush=True)
    i=len(t.data)
    t.type_command(command)
    t.expect(prompt,210 if rc else 12)
    text=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print(repr(text),flush=True)
    assert '!' not in text and expected in text.replace('\r\r\n','\r\n') and 'FAILED' not in text
    return text
try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',100)
        time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
    if held:
        t.expect('Enter: boot');os.write(t.master,b'\r')
        t.expect('A0:PATH A0:')
        t.expect('A0:INFO')
    t.expect(prompt,8 if held else 150)
    if mms and rc:
        test('assign m:=md0:','MD0');test('assign m:=');test('mmsinit','MMS active')
    if mms:
        free='Free bytes %08Xh'%((244992 if rc else 122240)-(32768 if B else 0))
        test('mmsfree',free)
    report=test('stat mem','bytes')
    if rc:
        assert ('HBIOS application banks: '+('7' if seven else '3')) in report
    if mms:
        assert ('Pinned '+('41472' if B else '8704')) in report
    assert 'Hello from' not in test('hello','?')
    test('place','PLACED')
    test('prompt $D$U$N>')
    test('hello before','Hello from HELLO.CPX BEFORE')
    test(':ver','BetterCP/M Banked 1.3')
    test('.ver','BetterCP/M Banked 1.3')
    if B:test('ver','BetterCP/M 1.3')
    def files():
        test('dir relay.txt','~\r\nA0: RELAY    TXT')
        test('type relay.txt',payload.decode()+'^')
        test('type exact.txt',exact.decode()+'^')
        test('type absent.zzz','NO FILE')
        test('type relay.txt',payload.decode()+'^')
    files()
    test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
    test('over','FILE WILL NOT FIT')
    test('rsx list','NDR')
    if mms:test('sweep','Sweep passed');test('mmsfree',free)
    files()
    test('hello after','Hello from HELLO.CPX AFTER')
    if B:test('ver','BetterCP/M 1.3')
    test('prompt')
    test('drop')
    assert 'Hello from' not in test('hello','?')
    test('ver','BetterCP/M Banked 1.3')
    test('place','PLACED')
    test('hello again','Hello from HELLO.CPX')
    test('drop')
    print('COMPLETE')
finally:
    (w/'terminal.bin').write_bytes(bytes(t.data))
    t.close()
