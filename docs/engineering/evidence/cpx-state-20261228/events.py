import os
from check_banked_cpx import *
from build_cpx_module import relocation_offsets
from sys import argv
mode=argv[1]
rc=mode.startswith('r')
k=62 if mode.endswith('l') else 63
s=Path(os.environ['LAB']).resolve()
base=Path(os.environ['MEDIA'])/('plain' if mode.endswith('p') else 'enabled')
image=base/('Banked-Boot.img' if rc else ('62/disks/drivea.dsk' if k==62 else 'disks/drivea.dsk'))
# Restrict fixed test addresses to the exact developer media layout.
import json,hashlib
assert mode in ('cp','cm','cl','rp','rm','rl')
ref=json.loads(Path('docs/engineering/evidence/2026-12-28-current-ccp.json').read_text())
key=('romwbw' if rc else 'cpmsim')+'-'+str(k)+('-mms' if mode.endswith('m') else '')
if hashlib.sha256(image.read_bytes()).hexdigest()!=ref[key]['original']:
    raise ValueError('unrecognized test image')
with TemporaryDirectory() as td:
 w=Path(td)
 def code(origin):
    return assemble(w,'z80asm','count',f"""        ASEG
        ORG {origin}
        DS 8,0
        LD A,B
        CP 5
        JR NZ,MISS
        LD A,(DE)
        CP 'Q'
        JR NZ,MISS
        LD HL,COUNT
        INC (HL)
        LD E,(HL)
        LD C,2
        CALL 5
        LD HL,04FDBH
        LD A,(HL)
        CP 051H
        JR Z,EXISTS
        LD (HL),051H
        INC HL
        LD (HL),'0'
        DEC HL
EXISTS: INC HL
        INC (HL)
        LD E,(HL)
        LD C,2
        CALL 5
        SCF
        RET
MISS:   OR A
        RET
COUNT:  DB '0'
STOP:   LD E,'!'
        LD C,2
        JP 5
        END
""",origin)
 data,l=code(32768)
 mod=bytearray(make_module(name='QTEST',version=(1,0),commands=['QTEST'],linked_base=32768,code=data,relocations=relocation_offsets(data,code(33025)[0],257),shutdown_offset=l['STOP']-32768))
 mod[4]=2
 mod.extend(b'BP\2\0'+bytes(16))
 mod.extend(struct.pack('<H',crc_hqx(mod,65535)))
 (w/'qtest.cpx').write_bytes(mod)
 (w/'diskdefs').write_text(DISKDEFS)
 with image.open('rb') as f: raw=f.read(SIZE)
 (w/'b').write_bytes(raw)
 subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b','qtest.cpx','0:qtest.cpx'],cwd=w,check=True)
 sdk=Path('sdk/banked').resolve()
 subprocess.run(['z80asm','-fb','-ocounter.bin',sdk/'counter.mac'],cwd=w,check=True)
 subprocess.run(['python3','-B',sdk/'leaf.py','pack','COUNTER','TICK','counter.bin','counter.rsx','--fixup','1'],cwd=w,check=True)
 (w/'ticktest.com').write_bytes(assemble(w,'z80asm','ticktest',(sdk/'client.mac').read_text(),256)[0])
 for name in ('counter.rsx','ticktest.com'):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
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
        i=len(t.data);t.type_command(line);t.expect(prompt,60)
        body=t.data[i:t.cursor].decode('latin1').replace('\r\r\n','\r\n').split('\r\n',1)[1].split('\r\nA0 ')[0].strip()
        print(line,repr(body),flush=True);return body
    if mode=='cm':assert b'MMS active' in t.data
    if rc and mode=='rm':
        run('assign m:=md0:');run('assign m:=');assert 'MMS active' in run('mmsinit')
    assert 'RSX updated' in run('rsx load counter')
    assert '01 counter' in run('ticktest')
    run('cpx load qtest')
    assert run('qtest')=='11' and run('qtest')=='22'
    body=run('max62' if rc and k==62 else 'big')
    assert '!' in body and ('64512' if k==63 else '62 KiB') in body
    assert run('qtest')=='13' and run('qtest')=='24'
    assert '02 counter' in run('ticktest')
    run('cpx load qtest')
    assert run('qtest')=='15'
    assert 'LOADED' in run('get ticktest.com')
    assert run('qtest')=='16'
    run('cpx unload qtest')
    run('cpx load qtest')
    assert run('qtest')=='17'
    print('PASS',mode)
 finally:
    t.close()
    Path('events-'+mode+'.side.txt').write_bytes(t.data)
