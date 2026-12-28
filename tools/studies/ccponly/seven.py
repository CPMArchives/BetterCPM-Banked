"""Run on disposable emulator media only. Arguments MODE BUILD LAB LOG."""
from check_banked_cpx import *
from sys import argv
import sys,hashlib
sys.path.insert(0,'sdk/banked')
import leaf
mode=argv[1]
kind=os.environ.get('KIND','large')
root,lab,log=map(Path,argv[2:])
rc=mode.startswith('r')
k=62 if mode.endswith('l') else 63
image=root/('plain' if mode.endswith('p') else 'enabled')/('Banked-Boot.img' if rc else ('62/disks/drivea.dsk' if k==62 else 'disks/drivea.dsk'))
assert image.is_file() and __debug__
with TemporaryDirectory() as td:
 w=Path(td)
 (w/'diskdefs').write_text(DISKDEFS)
 with image.open('rb') as f:(w/'b').write_bytes(f.read(SIZE))
 def put(name,data):
    (w/name).write_bytes(data)
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
 def carrier(i,large):
    code=bytes.fromhex('21')+struct.pack('<H',436 if large else 52)+bytes.fromhex('7e83776f2600c9')
    name='TEST'+chr(65+i)
    return bytes(leaf.package(name,name[-1]*4,code,1,large=large))
 modules=[carrier(i,kind=='large' or (kind=='mixed' and i%2)) for i in range(7)]
 payload=leaf.group(modules)
 print('group',len(payload),hashlib.sha256(payload).hexdigest(),flush=True)
 put('ALL.RSG',payload)
 bad=bytearray(payload)
 bad[-1]^=1
 struct.pack_into('<H',bad,6,crc_hqx(bad[128:],65535))
 put('LATE.RSG',bad)
 put('EXTRA.RSX',carrier(7,False))
 calls=''
 requests=''
 for i in range(7):
    calls+=f"""        LD C,182
        LD DE,REQ{i}
        CALL 5
        OR A
        JP NZ,0
        LD E,1
        CALL EXEC
        OR A
        JP NZ,0
        LD A,L
        ADD A,48
        LD E,A
        LD C,2
        CALL 5
"""
    requests+=f"""REQ{i}:   DB 1,20,0,0,'{chr(65+i)*4}',1,0
        DS 10,0
"""
 put('SEVEN.COM',assemble(w,'z80asm','seven','        ASEG\n        ORG 100H\n'+calls+'        JP 0\nEXEC:   JP (HL)\n'+requests+'        END\n',256)[0])
 guarded=os.getenv('ENTRY')=='1'
 local=os.getenv('LOCAL')=='1'
 if guarded or local:
    from entry import install
    install(w,root,image,rc,k,put,local)
 binding=os.getenv('BIND')=='1'
 if binding:
    from entry import install
    install(w,root,image,rc,k,put,'bind')
 txn=os.getenv('TXN')=='1'
 if txn:
    import transactions
    transactions.install(w,carrier,put,k)
 raw=(w/'b').read_bytes()
 print('disk',hashlib.sha256(raw).hexdigest(),flush=True)
 if rc:
    sim=lab/'RC2014/rc2014-usb'
    (w/'s.ide').write_bytes(ide_header(raw)+raw)
    cmd=[str(sim.resolve()),'-b','-a','-f','-r',str((lab/'RC2014/RCZ80_std.rom').resolve()),'-i','s.ide']
 else:
    sim=lab/'Banked-linear/cpmsim'
    (w/'disks/images').mkdir(parents=True)
    (w/'disks/drivea.dsk').write_bytes(raw)
    cmd=[str(sim.resolve())]
 t=Terminal(sim.resolve(),w,command=cmd)
 try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',60)
        time.sleep(.45);os.write(t.master,b'2');time.sleep(.25);os.write(t.master,b'\r')
        t.expect('Enter = auto',30);os.write(t.master,b'6' if k==62 else b'\r')
    t.expect('Enter: boot',40);os.write(t.master,b'\r')
    prompt=r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
    t.expect('A0:INFO',300);t.expect(prompt,120)
    def run(line,marker=''):
        i=len(t.data);start=time.monotonic()
        t.type_command(line);t.expect(prompt,180)
        body=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1]
        print(line,repr(body[:80]),round(time.monotonic()-start,3),flush=True)
        assert marker in body
        return body
    if os.getenv('SPLIT'):
        run('b2stat','+')
        run('var TEST=BankTwo')
        run('echo %TEST%','BankTwo')
        run('var TEST','BankTwo')
    if mode=='cm':assert b'MMS active' in t.data
    if mode=='rm':
        run('assign m:=md0:','MD0');run('assign m:=');run('mmsinit','MMS active')
    run('dir /ver','Resident RCP')
    if os.getenv('ROUNDTRIP'):
        run('var /help','VAR /SAVE')
        run('var /save work.var')
        run('var /clear')
        run('var TEST','VAR undefined.')
        run('var /load work.var')
        run('var TEST','BankTwo')
        run('alias HELLO=echo AliasWorks')
        run('hello','AliasWorks')
        run('echo %missing%','VAR undefined.')
        run('var a=First;var z=Last')
        assert 'Z=Last' in run('var','A=First')
        run('b2stat','-')
        print('PASS',mode)
        sys.exit(0)
    if txn:
        run('txn','+')
        run('rsx list','EEEE')
        run('dir /ver','Resident RCP')
        print('PASS',mode)
        sys.exit(0)
    if local:
        run('local','+')
        run('dir /ver','Resident RCP')
        print('PASS',mode)
        sys.exit(0)
    if guarded:
        run('stage','@')
        run('check','=')
        run('max62' if rc and k==62 else 'big','62 KiB' if k==62 else '64512')
        run('check','=')
    run('rsx late.rsg','RSX rejected')
    if guarded:run('check','=' if os.getenv('HIGH')=='1' else 'X')
    run('rsx all.rsg','RSX updated')
    if guarded and os.getenv('HIGH')=='1':run('check','=')
    run('seven','1111111')
    run('rsx extra.rsx','RSX rejected')
    run('rsx list','NDR')
    run('max62' if rc and k==62 else 'big','62 KiB' if k==62 else '64512')
    run('seven','2222222')
    run('rsx /u gggg','RSX updated')
    run('rsx extra.rsx','RSX rejected')
    run('dir /ver','Resident RCP')
    if guarded and os.getenv('HIGH')=='1':run('check','=')
    if os.getenv('SPLIT'):
        run('b2stat','-')
        run('echo %TEST%','BankTwo')
    if binding:
        run('bind','+')
        run('max62' if rc and k==62 else 'big','62 KiB' if k==62 else '64512')
        run('again','+')
        run('dir /ver','Resident RCP')
    print('PASS',mode)
 finally:
    t.close()
    (log/(mode+'.txt')).write_bytes(t.data)
