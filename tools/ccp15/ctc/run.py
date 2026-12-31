"""Disposable paired RomWBW driver and CPX workload."""
from pathlib import Path
import sys,os,time,subprocess,hashlib,struct
from binascii import crc_hqx
from check_banked_cpx import Terminal,ide_header,DISKDEFS,assemble,make_module
from build_cpx_module import relocation_offsets
if not __debug__: raise SystemExit('Assertions required')
sim,rom,img,w=[Path(a).resolve() for a in sys.argv[1:]]
w.mkdir()
(w/'diskdefs').write_text(DISKDEFS)
(w/'disk').write_bytes(img.read_bytes())
for p in (sim,rom,img):
    print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
def put(name,code):
    (w/name).write_bytes(code)
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',name,'0:'+name],cwd=w,check=True)
def assemble_at(origin):
    src=Path(__file__).with_name('timer.mac').read_text().format(origin=origin)
    return assemble(w,'z80asm','timer',src,origin)[0]
data=assemble_at(32768)
raw=bytearray(make_module(name='TIMER',version=(1,0),commands=['TIMER1','TIMER5','TIMER0'],
    linked_base=32768,code=data,relocations=relocation_offsets(data,assemble_at(33025),257)))
raw[4]=2
raw.extend(b'BP'+bytes([2])+bytes(17))
put('TIMER.CPX',raw+struct.pack('<H',crc_hqx(raw,65535)))
put('REPEAT.COM',assemble(w,'z80asm','repeat',"""        ASEG
        ORG 100H
        LD C,182
        LD DE,REQUEST
        CALL 5
        OR A
        JR NZ,BAD
        LD (ENTER+1),HL
        LD BC,700
NEXT:   PUSH BC
        LD E,128
        CALL ENTER
        POP BC
        OR A
        JR NZ,BAD
        LD A,L
        CP 3
        JR NZ,BAD
        DEC BC
        LD A,B
        OR C
        JR NZ,NEXT
        LD DE,OK
        JR PRINT
BAD:    LD DE,ERR
PRINT:  LD C,9
        CALL 5
        JP 0
ENTER:  JP 0
REQUEST: DB 1,20,0,0,'CTCH',1,0
        DS 10,0
OK:     DB 'DRIVER OK$'
ERR:    DB 'DRIVER ERROR$'
        END
""",256)[0])
d=(w/'disk').read_bytes()
(w/'guest.ide').write_bytes(ide_header(d)+d)
t=Terminal(sim,w,command=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom),'-i','guest.ide'])
prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
def run(cmd,expected=''):
    start=t.cursor
    t.type_command(cmd)
    t.expect(prompt,120)
    reply=t.data[start:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
    print(cmd,repr(reply[:96]))
    assert expected in reply and '?' not in reply and 'BAD INT' not in t.data.decode('latin1').upper()
try:
    t.expect(r'Boot \[H=Help\]:',120)
    time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
    t.expect(prompt,300)
    run('cpx unload rcp')
    run('cpx load timer')
    run('cpx list','TIMER.CPX')
    for rate in ('1','5'):
        run('timer'+rate)
        for _ in range(10):
            run('var a='+'x'*70)
            run('echo %A%','x'*70)
            run('var a=One')
            run('echo %A%','One')
        run('timer0')
    run('cpx unload timer')
    run('cpx load rcp')
    run('rsx load ctch','RSX updated')
    run('repeat','DRIVER OK')
    run('rsx unload ctch','RSX updated')
    run('dir /ver','Resident RCP')
    run('echo recovered','recovered')
    print('PROMPT PASS')
finally:
    (w/'console.bin').write_bytes(t.data)
    t.close()
