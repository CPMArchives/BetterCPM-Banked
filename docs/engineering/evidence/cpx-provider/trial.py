"""Run only on hash-matched disposable emulator media with assertions enabled."""
import os, hashlib, json, struct, re, subprocess, time, sys
from binascii import crc_hqx
from pathlib import Path
from tempfile import TemporaryDirectory
from check_banked_cpx import (fixture, assemble, make_module, DISKDEFS,
                              SIZE, ide_header, Terminal)
from build_cpx_module import relocation_offsets
from sys import argv
if not __debug__:
    raise RuntimeError('Enable assertions')
mode=argv[1]
negative=os.environ.get('REUSE_CONTROL')=='1'
rc=mode.startswith('r')
k=62 if mode.endswith('l') else 63
s=Path(os.environ['LAB']).resolve()
base=Path(os.environ['MEDIA'])/('plain' if mode.endswith('p') else 'enabled')
image=base/('Banked-Boot.img' if rc else ('62/disks/drivea.dsk' if k==62 else 'disks/drivea.dsk'))
bulk=os.environ.get("STOCK")=="1"
here=Path(__file__).resolve().parent
assert mode in ('cp','cm','cl','rp','rm','rl')
digest=hashlib.sha256(image.read_bytes()).hexdigest()
if bulk:
    key=('romwbw' if rc else 'cpmsim')+'-'+str(k)+('-mms' if mode.endswith('m') else '')
    assert digest==json.loads(Path('docs/engineering/evidence/2026-12-28-current-ccp.json').read_text())[key]['original']
else:
    assert digest==json.loads((here/'digests.json').read_text())[mode]
print(mode,digest,flush=True)
with TemporaryDirectory() as td:
 w=Path(td)
 with image.open('rb') as f: raw=f.read(SIZE)
 (w/'b').write_bytes(raw)
 (w/'diskdefs').write_text(DISKDEFS)
 def put(name,data):
    (w/name).write_bytes(data)
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
 off=(94336 if mode=='rl' else 32896)+0x1b00
 ov=raw[off:off+80]
 assert ov[18]==1 and ov[24]==1 and ov[65:70]==bytes.fromhex('06003e04cd')
 slot=int.from_bytes(ov[19:21],'little')
 stride=ov[25]
 route=int.from_bytes(ov[70:72],'little')
 def probe(letter,schema):
    def code(origin):
        src=(here/'probe.mac').read_text()
        if negative:
            assert mode=='cp' and not bulk
            src=src.replace('LD A,(SH)\n        LD (OWNER),A','XOR A\n        LD (OWNER),A')
        if bulk:
            src=(here/'bulk.mac').read_text()+src[src.index('FAILED:'):]
        src=src.format(origin=origin,letter=letter,schema=schema,base='QUVW'.index(letter)*28,route=route,slot=slot,stride=stride)
        return assemble(w,'z80asm','probe',src,origin)[0]
    data=code(32768)
    name=letter+'TEST'
    mod=bytearray(make_module(name=name,version=(1,schema),commands=[name],linked_base=32768,code=data,relocations=relocation_offsets(data,code(33025),257)))
    mod[4]=2
    mod.extend(b'BP'+bytes([2])+bytes(17))
    return mod+struct.pack('<H',crc_hqx(mod,65535))
 for letter in 'QU':
    put(letter+'TEST.CPX',probe(letter,1))
 put('NEW.CPX',probe('Q',2))
 sdk=Path('sdk/banked').resolve()
 sys.path.insert(0,str(sdk))
 from leaf import package
 store=assemble(w,'z80asm','store',(here/'store.mac').read_text(),0)[0]
 print('Store bytes',len(store),slot,stride,route,flush=True)
 put('STORE.RSX',package('STORE','CVAL',store,1))
 for n,flag in [('CVFILL',0),('CVCHECK',1)]:
    src='READING EQU '+str(flag)+'\n'+(here/'span.mac').read_text()
    if bulk and flag: src=src.replace('0A5H','05AH')
    put(n+'.COM',assemble(w,'z80asm',n,src,256)[0])
 (w/'shell.inc').write_bytes((sdk/'shell/shell.inc').read_bytes())
 put('CVREAD.COM',assemble(w,'z80asm','read',(here/'read.mac').read_text(),256)[0])
 put('NEST.COM',assemble(w,'z80asm','nest',(here/'nest.mac').read_text(),256)[0])
 put('FAIL.CPX',fixture(w,'FAIL',3,True))
 raw=(w/'b').read_bytes()
 if rc:
    sim=s/'RC2014/rc2014-usb'
    (w/'s.ide').write_bytes(ide_header(raw)+raw)
    cmd=[str(sim),'-b','-a','-f','-r',str(s/'RC2014/RCZ80_std.rom'),'-i','s.ide']
 else:
    sim=s/'Banked-linear/cpmsim'
    (w/'disks/images').mkdir(parents=True)
    (w/'disks/drivea.dsk').write_bytes(raw)
    cmd=[str(sim)]
 t=Terminal(sim,w,command=cmd)
 try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',60)
        time.sleep(.45);os.write(t.master,b'2');time.sleep(.25);os.write(t.master,b'\r')
        t.expect('Enter = auto',30);os.write(t.master,b'6' if k==62 else b'\r')
    t.expect('Enter: boot',40);os.write(t.master,b'\r')
    prompt=r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
    t.expect('A0:INFO',60);t.expect(prompt,30)
    def run(line):
        i=len(t.data);t.type_command(line)
        if line=='nest': t.expect('Q1[13]',240 if rc else 9)
        if line=='nest': t.expect('Q1[24]',240 if rc else 9)
        t.expect(prompt,120 if rc else 9)
        body=t.data[i:t.cursor].decode('latin1').replace('\r\r\n','\r\n').split('\r\n',1)[1].split('\r\nA0 ')[0].strip()
        if line=='nest': body=t.data[i:t.cursor].decode('latin1')
        print(line,repr(body),flush=True);return body
    if mode=='cm':assert b'MMS active' in t.data
    if rc and mode=='rm':
        run('assign m:=md0:');run('assign m:=');assert 'MMS active' in run('mmsinit')
    assert 'RSX updated' in run('rsx load store')
    edge='max62' if rc and k==62 else 'big'
    assert 'SPAN OK' in run('cvfill')
    assert ('64512' if k==63 else '62 KiB') in run(edge)
    if bulk:
        run('cpx load qtest')
        assert 'PRIVATE SPAN OK' in run('qtest')
        assert ('64512' if k==63 else '62 KiB') in run(edge)
        assert 'SPAN OK' in run('cvcheck')
        print('PASS stock',mode)
        sys.exit(0)
    assert 'SPAN OK' in run('cvcheck')
    run('cpx load qtest')
    assert run('qtest')=='Q01'
    assert 'RSX updated' in run('rsx load shell')
    assert run('qtest')=='Q02'
    assert ('64512' if k==63 else '62 KiB') in run('max62' if rc and k==62 else 'big')
    assert run('qtest')=='Q03'
    run('cpx load utest')
    assert run('utest')=='U01'
    run('cpx load qtest')
    assert 'CPX unavailable' in run('cpx load missing')
    assert run('qtest')=='Q04'
    assert 'PUBLIC SAW 4' in run('cvread')
    assert 'LOADED' in run('get cvcheck.com')
    assert run('qtest')=='Q05'
    run('cpx load fail')
    assert '3?' in run('qtest')
    run('cpx unload fail')
    assert run('qtest')=='Q06'
    for cycle in range(3):
        if cycle==1:
            assert 'RSX updated' in run('rsx unload shll')
            assert 'RSX updated' in run('rsx load shell')
        body=run('nest')
        if cycle==1 and negative:
            assert re.findall(r'Q[0-3][0-9]',body)==['Q13','Q23','Q33','Q34','Q24','Q14']
            print('REPRODUCED shell counter reuse')
            sys.exit(0)
        assert re.findall(r'Q[0-3][0-9]',body)==['Q11','Q21','Q31','Q32','Q22','Q12'],body
    assert run('qtest')=='Q07'
    run('cpx unload qtest')
    assert run('utest')=='U02'
    run('cpx load qtest')
    assert run('qtest')=='Q01'
    assert run('qtest')=='Q02'
    run('pip qtest.cpx=new.cpx')
    assert run('qtest')=='Q01'
    assert run('utest')=='U03'
    assert 'RSX updated' in run('rsx unload cval')
    assert run('qtest')=='?'
    assert 'RSX updated' in run('rsx load store')
    assert run('qtest')=='Q01'
    assert run('utest')=='U01'
    assert ('64512' if k==63 else '62 KiB') in run(edge)
    assert run('qtest')=='Q02'
    assert 'TPA available: '+str(k)+'K' in run('cpx list')
    print('PASS',mode)
 finally:
    t.close()
    Path(os.environ['RESULTS']).joinpath('state-'+mode+'.txt').write_bytes(t.data)
