"""Boundary checks on fresh disposable copies. Same inputs as probe.py."""
from check_banked_cpx import *
from sys import argv
mode=argv[1]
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
 for name,tail in [('RETMAX','c9'),('JPMAX','c30000'),('BDMAX','0e00c30500'),('BIOMAX','2a0100e9')]:
    code=bytes.fromhex('3a')+struct.pack('<H',255+1024*k)+bytes.fromhex('fe5ac200001e210e02cd0500'+tail)
    put(name+'.COM',code.ljust(1024*k-1,b'\0')+b'Z')
 for name,n in [('FITS',0),('PLUS',256)]:
    size=(0x1100 if rc else 0x3100)+n
    code=bytes(8)+bytes.fromhex('78fe0420051afe')+name[0].encode()+bytes.fromhex('2802b7c91e400e02cd050037c9')
    raw=bytearray(make_module(name=name,version=(1,0),commands=[name],linked_base=32768,
                  code=code.ljust(size,b'\0'),relocations=[]))
    raw[4]=2
    raw.extend(b'BP\2\0'+bytes(16))
    put(name+'.CPX',raw+struct.pack('<H',crc_hqx(raw,65535)))
 raw=(w/'b').read_bytes()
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
    t.expect('A0:INFO',60);t.expect(prompt,30)
    def run(line,marker=''):
        i=len(t.data);start=time.monotonic()
        t.type_command(line);t.expect(prompt,90)
        body=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1]
        print(line,repr(body[:80]),round(time.monotonic()-start,3),flush=True)
        assert marker in body
        return body
    if mode=='cm':assert b'MMS active' in t.data
    if mode=='rm':
        run('assign m:=md0:','MD0');run('assign m:=');run('mmsinit','MMS active')
    run('dir /ver','Resident RCP')
    for line in ('retmax','jpmax','bdmax','biomax'):run(line,'!')
    run('cpx load fits')
    run('fits','@')
    run('cpx unload fits')
    run('cpx load plus','CPX unavailable')
    assert '@' not in run('plus')
    run('dir /ver','Resident RCP')
    print('PASS',mode)
 finally:
    t.close()
    (log/(mode+'.txt')).write_bytes(t.data)
