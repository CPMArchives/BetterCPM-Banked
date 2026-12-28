from check_banked_cpx import *
from sys import argv
import shutil
mode=argv[1]
lab=Path(os.environ['LAB']).resolve()
std=mode in ('flat','rom')
rc=mode.startswith('r')
k=62 if mode.endswith('l') else 63
table=(0xe266 if rc else 0xe26b) if std else 0x4fe0
values=table+32 if std else 0x4fda
def fixture(w,letter):
 name=letter+'TEST'
 data,_=assemble(w,'z80asm',name,f"""        ASEG
        ORG 08000H
        DS 8,0
        LD A,B
        CP 5
        JR NZ,MISS
        LD A,(DE)
        CP '{letter}'
        JR NZ,MISS
        LD HL,{table}
        LD DE,{values}
        LD B,4
LOOP:   CP (HL)
        JR Z,FOUND
        INC DE
        LD C,8
STEP:   INC HL
        DEC C
        JR NZ,STEP
        DJNZ LOOP
MISS:   OR A
        RET
FOUND:  EX DE,HL
        INC (HL)
        LD A,(HL)
        PUSH AF
        LD E,'{letter}'
        LD C,2
        CALL 5
        POP AF
        ADD A,'0'
        LD E,A
        LD C,2
        CALL 5
        SCF
        RET
        END
""",32768)
 raw=bytearray(make_module(name=name,version=(1,0),commands=[name],linked_base=32768,code=data,relocations=[]))
 raw[4]=2
 raw.extend(b'BP'+bytes([2])+bytes(17))
 (w/(name+'.CPX')).write_bytes(raw+struct.pack('<H',crc_hqx(raw,65535)))
seq=[('cpx load qtest',''),('qtest','Q1'),('qtest','Q2'),('cpx load utest',''),('utest','U1'),('cpx load vtest',''),('vtest','V1'),('vtest','V2'),('vtest','V3'),('cpx load wtest','CPX profile error'),('cpx load qtest',''),('cpx unload wtest',''),('qtest','Q3'),('utest','U2'),('vtest','V4'),('cpx unload utest',''),('vtest','V5'),('cpx load utest',''),('utest','U1'),('cpx unload utest',''),('cpx unload rcp',''),('qtest','Q4'),('vtest','V6'),('cpx load rcp',''),('cpx list','RCP'),('large' if rc else 'b:large','LOADED') if std else ('max62' if rc and k==62 else 'big','62 KiB' if k==62 else '64512'),('qtest','Q5'),('vtest','V7'),('cpx unload qtest',''),('cpx load qtest',''),('qtest','Q1'),('vtest','V8')]
with TemporaryDirectory() as td:
 w=Path(td)
 (w/'disks/images').mkdir(parents=True)
 a=w/'disks/drivea.dsk'
 if std:
    root=Path('work/profiles/romwbw-hbios/romwbw/build/romwbw') if rc else Path('flat')
    if not rc:
        orig=Path(os.environ['STD_IMAGES'])
        shutil.copy(orig/'diskdefs',w)
        for x in 'bcd':shutil.copy(next(orig.glob('*Work*')),w/f'disks/drive{x}.dsk')
        shutil.copy(next(root.glob('*Distribution*.dsk')),a)
    else:
        shutil.copy(root/'diskdefs',w)
        shutil.copy(root/'system.img',a)
    (w/'LARGE.COM').write_bytes(bytes.fromhex('3affe0fe5ac200001113010e09cd0500c30000')+b'LOADED$'+bytes(57344-27)+b'Z')
 else:
    root=Path('media')/('plain' if mode.endswith('p') else 'enabled')
    image=root/('Banked-Boot.img' if rc else ('62/disks/drivea.dsk' if k==62 else 'disks/drivea.dsk'))
    (w/'diskdefs').write_text(DISKDEFS)
    with image.open('rb') as f:a.write_bytes(f.read(SIZE))
 for letter in 'QUVW':fixture(w,letter)
 for f in list(w.glob('*.CPX'))+list(w.glob('*.COM')):
    dst=w/'disks/driveb.dsk' if f.suffix=='.COM' and not rc else a
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-default' if std and not rc else 'bettercpm-romwbw',dst,f,'0:'+f.name],cwd=w,check=True)
 if mode=='flat':
    import sys
    sys.path.insert(0,"standard/tools")
    from test_z80pack_sysgen_install import session
    sim=Path(os.environ['STD_SIM'])
    out=session(sim,w/'disks',[(c.upper().encode()+b'\r',b'A0>_ ',12) for c,m in seq],Path(mode+'.txt'))
    print([line for line in out.replace(b'\r',b'\n').splitlines() if line and not line.startswith(b'A0>')][-35:])
    assert re.findall(rb'\n([QUVW][0-9]|LOADED)\r',out)==[m.encode() for c,m in seq if m and m not in ('RCP','CPX profile error')]
 else:
    if mode=='rom':
        sim=lab/'RomWBW/romwbw_emu'
        cmd=[str(sim),'--romwbw='+str(lab/'RomWBW/emu_avw.rom'),'--disk0='+str(a),'--boot=2','--no-config','--strict-io','--max-instructions=2000000000','--escape=none']
    elif rc:
        raw=a.read_bytes()
        sim=lab/'RC2014/rc2014-usb'
        (w/'s.ide').write_bytes(ide_header(raw)+raw)
        cmd=[str(sim),'-b','-a','-f','-r',str(lab/'RC2014/RCZ80_std.rom'),'-i','s.ide']
    else:
        sim=lab/'Banked-linear/cpmsim'
        cmd=[str(sim)]
    t=Terminal(sim,w,command=cmd)
    try:
        if rc and not std:
            t.expect(r'Boot \[H=Help\]:',60)
            time.sleep(.45);os.write(t.master,b'2');time.sleep(.25);os.write(t.master,b'\r')
            t.expect('Enter = auto',30);os.write(t.master,b'6' if k==62 else b'\r')
        if not std:
            t.expect('Enter: boot',40);os.write(t.master,b'\r')
            t.expect('A0:INFO',60)
        prompt=r'A0> (?:A0> )?_' if std else r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
        t.expect(prompt,45)
        if mode=='cm':assert b'MMS active' in t.data
        if mode=='rm':seq=[('assign m:=md0:','MD0'),('assign m:=',''),('mmsinit','MMS active')]+seq
        for line,marker in seq:
            i=len(t.data);t.type_command(line);t.expect(prompt,50)
            body=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1]
            print(line,repr(body[:65]),flush=True)
            assert marker in body
    finally:
        t.close()
        Path(mode+'.txt').write_bytes(t.data)
 print('PASS',mode)
