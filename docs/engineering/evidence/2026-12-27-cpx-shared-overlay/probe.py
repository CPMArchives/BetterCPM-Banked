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
assert option in ('disk','cache')
cache=option=='cache'
rc=plat=='romwbw'
mms=profile=='mms'
k='63' if mms else profile
b=(P/'plain' if profile=='63' else P)/f'{plat}-{k}-build'
w=P/'shared'/'runs'/('-'.join(sys.argv[1:]))
w.mkdir(parents=True,exist_ok=True)
def asm(name,org,body):
    return assemble(w,'z80asm',name,f'        ASEG\n        ORG {org}\n'+body+'\n        END\n',org)[0]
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
import binascii
assert binascii.crc_hqx(ccp,65535)==0
original=bytes(raw)
# Variant uses a shell-owned dispatch root when installed. Initially points at PROMPT.
ccp[0xf5e:0xf61]=bytes.fromhex('2afc3f')
ccp[-10:-2]=b'CPXRAM'+word(0x3382)
if cache:
    assert ccp[0x77:0x7a]==bytes.fromhex('cdc32c')
    ccp[0x77:0x7a]=bytes.fromhex('cdf63f')
    ccp[-10:-2]=bytes.fromhex('af32be4fc3c32c00')
    ccp[0xf5e:0xf61]=bytes.fromhex('2a8618')
ccp[-2:]=struct.pack('>H',binascii.crc_hqx(ccp[:-2],65535))
raw[cc:cc+8704]=ccp
assert binascii.crc_hqx(ccp,65535)==0 and raw[:cc]==original[:cc] and raw[cc+8704:]==original[cc+8704:]
print('shell',cc,hashlib.sha256(ccp).hexdigest())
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
if mms:
    size=(244736 if rc else 121984)
    s=(P/'source/src/banked/mms/rc/sweep.mac').read_text()
    s=s.replace('LD DE,3\n','LD DE,%d\n'%(size>>16),1).replace('LD DE,0BC00H','LD DE,%d'%(size&65535),1)
    data=assemble(w,'z80asm','sweep',s,0xc000)[0]
    put('sweep.com',b'\xc3\0\xc0'.ljust(0xbf00,b'\0')+data)
    print('sweep',size)
base=0x8000 if rc or k=='62' else 0x9000
top=0xc000 if rc and k=='63' else 0xf000
pages=(top-base-3072)//256
def src(name):
    return f'BASE EQU {base}\nTOP EQU {top//256}\n'+(P/'shared'/(name+('-cache' if cache else '')+'.mac')).read_text()
gate=asm('bootstrap',0x4f00,src('gate'))
mgr=asm('overlaymgr',base,src('manager'))
assert len(gate)==256 and len(mgr)<=1536
print('base',hex(base),'top',hex(top),'pages',pages,'mgr',len(mgr))
put('cpxstudy.sys',mgr.ljust(1536,b'\0'))
sysbank=50 if rc else 0
app=sysbank+(2 if rc else 1)
def switch(n):
    if rc:return f'        LD A,{n}\n        OUT (120),A\n        INC A\n        OUT (121),A\n'
    return f'        LD A,{n}\n        OUT (21),A\n'
body=asm('enable',0x9100,'        DI\n        LD SP,0BFFFH\n'+switch(sysbank)+'''        LD HL,('''+('03FF6H' if cache else '03FFCH')+''')
        LD DE,'''+('032AFH' if cache else '03382H')+'''
        OR A
        SBC HL,DE
        JR NZ,FAIL
        LD HL,09400H
        LD DE,04F00H
        LD BC,256
        LDIR
        LD HL,04F00H
        LD (03382H),HL
        LD DE,OK
        JR FIN
FAIL:   LD DE,BAD
FIN:
'''+switch(app)+'''        LD C,9
        CALL 5
        JP 0
OK:     DB 'CHAIN READY$'
BAD:    DB 'WRONG CCP$'
''')
put('enable.com',b'\xc3\0\x91'.ljust(0x9000,b'\0')+body.ljust(768,b'\0')+gate)
from build_cpx_module import make_module
def sample(name,np):
    # Distinct active packages include a check at the far end of each image.
    src="""        DW 0,ENTRY,0,0
ENTRY:  LD A,B
        CP 4
        JR NZ,MISS
        LD HL,KEY
        LD B,4
CHECK:  LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC DE
        INC HL
        DJNZ CHECK
        LD A,(TAIL)
        CP """+str(ord(name[0]))+"""
        JR NZ,MISS
        LD DE,MSG
        LD C,9
        CALL 5
        SCF
        RET
MISS:   OR A
        RET
KEY:    DB '"""+name+"""'
MSG:    DB '"""+name+""" active',13,10,'$'
        DS """+str(np*256-1)+"""-($-ORIGIN),0
TAIL:   DB '"""+name[0]+"""'
"""
    a,b=[asm(name+str(n),n,'ORIGIN EQU '+str(n)+'\n'+src) for n in [0x4000,0x4101]]
    assert len(a)==np*256
    return make_module(name=name,version=(1,0),commands=[name],linked_base=0x4000,code=a,relocations=relocation_offsets(a,b,257))
put('rcp.cpx',(P/'source/build/cpx/RCP.CPX').read_bytes())
for name,np in [('BRAV',4),('TELL',8),('FULL',pages-33-4-8),('MORE',1)]:
    put(name.lower()+'.cpx',sample(name,np))
tiny=['PKAA','PKBB','PKCC','PKDD','PKEE','PKFF','PKGG','PKHH']
for name in tiny:put(name.lower()+'.cpx',sample(name,1))
broken=bytearray(sample('OOPS',1));broken[-10]^=1
put('oops.cpx',broken)
put('bad.cpx',b'not a CPX'.ljust(512,b'\0'))
payload=b'BEG-'+b'1234567890'*13+b'-END'
put('relay.txt',payload+b'\x1a')
if 'stress' in sys.argv:
    put('peak.cpx',sample('PEAK',pages-33))
    for op,old,new in [('hide','CPX','OFF'),('show','OFF','CPX')]:
        put(op+'.com',asm(op,256,f"""        LD DE,FC
        LD C,23
        CALL 5
        INC A
        JP Z,0
        LD DE,MSG
        LD C,9
        CALL 5
        JP 0
FC:     DB 1,'PEAK    {old}'
        DS 4,0
        DB 1,'PEAK    {new}'
        DS 8,0
MSG:    DB 'MEDIA CHANGED$'
"""))
root=P.parent/'PlatformLab'
if rc:
    data=(w/'boot.img').read_bytes()
    (w/'session.ide').write_bytes(ide_header(data)+data)
    sim=root/'RC2014/rc2014-usb'
    rom=root/'RC2014'/'RCZ80_std.rom'
    digest=hashlib.sha256(rom.read_bytes()).hexdigest()
    assert digest==('d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb')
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
    i=len(t.data); start=time.monotonic()
    t.type_command(command)
    t.expect(prompt,210 if rc else 12)
    text=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print('seconds',round(time.monotonic()-start,3),repr(text[-230:]),flush=True)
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
        free='Free bytes %08Xh'%((244992 if rc else 122240))
        test('mmsfree',free)
    report=test('stat mem','bytes')
    if rc:
        assert ('HBIOS application banks: '+'3') in report
    if mms:
        assert ('Pinned '+'8704') in report
    def inventory(names,p):
        test('xl',''.join(n.ljust(8) for n in names)+f'{p:02X}h free pages')
    def add(name,p):test('xl '+name,f'{p:02X}h free pages')
    def remove(name):test('xu '+name,'CPX removed')
    def exercise():
        test('ver','BetterCP/M 1.3')
        test('dir relay.txt','RELAY    TXT')
        test('type relay.txt',payload.decode())
        test('brav','BRAV active')
        test('tell','TELL active')
    test('enable','CHAIN READY')
    inventory([],pages)
    add('rcp',pages-33)
    if 'stress' in sys.argv:
        add('peak',0)
        test('peak','PEAK active')
        test('xl more','CPX refused')
        inventory(['RCP','PEAK'],0)
        test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
        test('peak','PEAK active')
        test('hide','MEDIA CHANGED')
        assert 'CPX unavailable' in test('ver','BetterCP/M 1.3')
        test('peak','?')
        test('show','MEDIA CHANGED')
        test('peak','PEAK active')
        remove('peak')
        test('peak','?')
        test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
        test('ver','BetterCP/M 1.3')
        test('type relay.txt',payload.decode())
        test('prompt $D$U$N>')
        inventory(['RCP'],pages-33)
        print('COMPLETE')
        sys.exit(0)
    add('brav',pages-37)
    add('tell',pages-45)
    inventory(['RCP','BRAV','TELL'],pages-45)
    exercise()
    if cache:
        test('tell','[hit]TELL active')
        test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
        test('tell','[new]TELL active')
        test('tell','[hit]TELL active')
    test(':ver','BetterCP/M Banked 1.3')
    test('.ver','BetterCP/M Banked 1.3')
    test('xl oops','CPX refused')
    test('xl bad','CPX refused')
    test('xl rcp','CPX refused')
    test('xl absent','CPX refused')
    add('full',0)
    test('full','FULL active')
    test('xl more','CPX refused')
    inventory(['RCP','BRAV','TELL','FULL'],0)
    test('big','PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed')
    test('over','FILE WILL NOT FIT')
    test('rsx list','NDR')
    if mms:test('sweep','Sweep passed');test('mmsfree',free)
    test('full','FULL active')
    exercise()
    remove('brav')
    inventory(['RCP','TELL','FULL'],4)
    test('brav','?')
    test('tell','TELL active')
    test('full','FULL active')
    test('type relay.txt',payload.decode())
    add('brav',0)
    test('brav','BRAV active')
    remove('full')
    remove('rcp')
    test('ver','BetterCP/M Banked 1.3')
    test('tell','TELL active')
    remove('tell')
    remove('brav')
    inventory([],pages)
    for i,name in enumerate(tiny):add(name.lower(),pages-i-1)
    inventory(tiny,pages-8)
    test('xl more','CPX refused')
    for name in tiny:test(name.lower(),name+' active')
    remove('pkdd')
    add('more',pages-8)
    test('more','MORE active')
    inventory(tiny[:3]+tiny[4:]+['MORE'],pages-8)
    print('COMPLETE')
finally:
    (w/'terminal.bin').write_bytes(bytes(t.data))
    t.close()
