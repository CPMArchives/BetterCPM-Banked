"""Disposable emulators only. No device input. PYTHONPATH=tools python3 -B probe.py cp MEDIA LAB LOGDIR"""
from check_banked_cpx import *
from banked_ccp_media import views
from sys import argv
from hashlib import sha256
auto=os.getenv('AUTO')=='1'
mode=argv[1]
root,lab,log=map(lambda p:Path(p).resolve(),argv[2:])
assert mode in ('cp','cm','cl','rp','rm','rl') and __debug__
rc=mode.startswith('r')
k=62 if mode.endswith('l') else 63
image=root/('plain' if mode.endswith('p') else 'enabled')/('Banked-Boot.img' if rc else ('62/disks/drivea.dsk' if k==62 else 'disks/drivea.dsk'))
assert image.is_file()
with TemporaryDirectory() as td:
 w=Path(td)
 (w/'diskdefs').write_text(DISKDEFS)
 with image.open('rb') as f: raw=bytearray(f.read(SIZE))
 slot=bytes(raw[i] for i in views(image.stat().st_size)[int(rc and k==62)])
 assert slot[9:13]==b'BCP1'
 if not rc:
    assert raw[12] in (12,16)
    bank=raw[12]
    if bank==16:
        bank=11 # disposable last RAM disk bank. Do not mount it.
    else:
        raw[12]+=1
 (w/'b').write_bytes(raw)
 def cp(a,b):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',a,b],cwd=w,check=True)
 cp('0:rcp.cpx','carrier')
 rawrcp=(w/'carrier').read_bytes()
 base,size,alloc,entry,_,_,n,h=struct.unpack_from('<8H',rawrcp,10)
 assert (size,alloc,n)==(7993,8192,731)
 code=bytearray(rawrcp[h:h+size])
 for off in struct.unpack_from('<%dH'%n,rawrcp,48):
    value=struct.unpack_from('<H',code,off)[0]
    struct.pack_into('<H',code,off,(value+0x4000-base)&65535)
 print('slot',sha256(slot).hexdigest(),'RCP relocated',sha256(code).hexdigest(),flush=True)
 i=slot.index(bytes.fromhex('5e2356ed53'))-11
 assert slot[i:i+6]==bytes.fromhex('2a86187cb5c8') and slot[i+18]==17
 data=int.from_bytes(slot[i+19:i+21],'little')
 count=int.from_bytes(slot[i+22:i+24],'little')
 # RCZ80_std only. Borrow two pages on an empty disposable MD0 with no other clients.
 def select(b):
    if rc:return f'LD A,{b}\n        OUT (120),A\n        INC A\n        OUT (121),A'
    return f'LD A,{b}\n        OUT (21),A'
 private=select(40 if rc else bank)
 app=select(52 if rc else 1)
 checkbank='' if rc else f'IN A,(20)\n        CP {bank+1}\n        JP C,0'
 bridge,labels=assemble(w,'z80asm','bridge',f"""        ASEG
        ORG 09000H
START:  {checkbank}
        DI
        LD SP,09FF0H
        {private}
        LD HL,0A000H
        LD DE,01E00H
        LD BC,04580H
        LDIR
        LD A,0C3H
        LD (5),A
        LD HL,GATE
        LD (6),HL
""" + (f"""        LD A,90
        LD (07FFFH),A
        LD HL,06200H
        LD DE,06201H
        LD BC,{7678 if auto else 383}
        LD (HL),0
        LDIR
""" if auto else "") + f"""        JR GO
AGAIN:  {checkbank}
        DI
        LD SP,09FF0H
        {private}
GO:     LD HL,(06100H)
        LD DE,0ABCDH
        OR A
        SBC HL,DE
        JR NZ,BAD
        CALL 06000H
        JR EXIT
BAD:    LD E,'?'
        LD C,2
        CALL GATE
EXIT:   {app}
        JP 0
GATE:   LD A,C
        CP 9
        JR NZ,LOOK
        PUSH DE
        LD HL,09400H
LOOP:   LD A,(DE)
        LD (HL),A
        INC HL
        INC DE
        CP '$'
        JR NZ,LOOP
        POP DE
        LD DE,09400H
LOOK:   {app}
        CALL 5
        DI
        PUSH AF
        {private}
        POP AF
        RET
        END
""",0x9000)
 guest,sym=assemble(w,'z80asm','guest',f"""        ASEG
        ORG 06000H
""" + (f"""        LD A,(07FFFH)
        CP 90
        RET NZ
""" if auto else "") + f"""        LD HL,(06104H)
        LD DE,06200H
        OR A
        SBC HL,DE
        RET NZ
        LD A,(06106H)
        LD HL,06107H
        CP (HL)
        RET NZ
        LD HL,06102H
        CP (HL)
        RET NZ
        LD A,(HL)
        LD HL,06200H
        LD BC,{7679 if auto else 384}
VERIFY: CP (HL)
        RET NZ
        INC HL
        DEC BC
        LD D,A
        LD A,B
        OR C
        LD A,D
        JR NZ,VERIFY
        INC A
        LD (06102H),A
        LD HL,06200H
        LD (HL),A
        LD DE,06201H
        LD BC,{7678 if auto else 383}
        LDIR
        ADD A,'0'
        LD E,A
        LD C,2
        CALL 5
        LD HL,FIRST
        LD (01886H),HL
        LD HL,LINE
        LD DE,{data}
        LD BC,8
        LDIR
        LD A,8
        LD ({count}),A
        CALL {0x1e00+i}
        RET
FIRST:  DW SECOND,ONE,0,0
SECOND: DW 04000H,TWO,0,0
ONE:    LD HL,06106H
        INC (HL)
        OR A
        RET
TWO:    LD HL,06107H
        INC (HL)
        LD C,182
        LD DE,REQUEST
        CALL 5
        OR A
        LD E,'-'
        JR NZ,SHOW
        LD E,'+'
SHOW:   LD C,2
        CALL 5
        LD HL,REQUEST
        LD DE,09500H
        LD BC,20
        LDIR
        LD DE,09500H
        LD C,182
        CALL 5
        OR A
        LD E,'N'
        JR NZ,RESULT
        LD E,'Y'
RESULT: LD C,2
        CALL 5
        OR A
        RET
REQUEST: DB 1,20,0,0,'TICK',1,0
        DS 10,0
        RET
LINE:   DB 'DIR /VER',0
        END
""",0x6000)
 assert len(guest)<256
 print('bridge',len(bridge),labels,'guest',len(guest),sym,flush=True)
 for name,start in [('seed',True),('again',False)]:
    com=b'\xc3'+struct.pack('<H',labels['START' if start else 'AGAIN'])+bytes(0x9000-259)+bridge
    if start:
        com=com.ljust(0x9f00,b'\0')+slot+code.ljust(8192,b'\0')+guest.ljust(256,b'\0')+bytes.fromhex('cdab00000062')+bytes(634)
    (w/(name+'.com')).write_bytes(com)
    cp(name+'.com','0:'+name+'.com')
 sdk=Path("sdk/banked").resolve()
 subprocess.run(['z80asm','-fb','-ocounter.bin',sdk/'counter.mac'],cwd=w,check=True)
 subprocess.run(['python3','-B',sdk/'leaf.py','pack','COUNTER','TICK','counter.bin','counter.rsx','--fixup','1'],cwd=w,check=True)
 (w/'ticktest.com').write_bytes(assemble(w,'z80asm','ticktest',(sdk/'client.mac').read_text(),256)[0])
 for name in ('counter.rsx','ticktest.com'):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
 raw=bytearray((w/'b').read_bytes())
 if auto:
    from automatic import host
    host(w,raw,rc,private,labels['GATE'])
 if rc:
    sim=lab/'RC2014/rc2014-usb'
    (w/'s.ide').write_bytes(ide_header(raw)+raw)
    cmd=[str(sim),'-b','-a','-f','-r',str(lab/'RC2014/RCZ80_std.rom'),'-i','s.ide']
 else:
    sim=lab/'Banked-linear/cpmsim'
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
    if auto:
        t.expect('Mini CCP 1',50)
        t.expect('mini A0# ',60)
        if mode=='cm':assert b'MMS active' in t.data
        def send(line,marker):
            for ch in line:
                os.write(t.master,ch.encode())
                t.expect(ch)
            os.write(t.master,b'\r')
            t.expect(marker,90)
            t.expect('mini A0# ',60)
            print(line,marker,flush=True)
        if mode=='rm':
            send('assign m:=md0:','MD0')
            send('assign m:=','M:=')
            send('mmsinit','MMS active')
        send('seed','2-NDIR')
        for i in range(3,6):
            send('max62' if rc and k==62 else 'big',str(i)+'-NDIR')
        assert t.data.count(b'PASS 64512 through FCFFh' if k==63 else b'62 KiB COM passed')==3
        print('PASS',mode)
    else:
        prompt=r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
        t.expect('A0:INFO',60);t.expect(prompt,30)
        def run(line):
            start=time.monotonic()
            i=len(t.data);t.type_command(line);t.expect(prompt,60)
            body=t.data[i:t.cursor].decode('latin1').replace('\r\r\n','\r\n').split('\r\n',1)[1].split('\r\nA0 ')[0].strip()
            print(line,repr(body),round(time.monotonic()-start,3),flush=True);return body
        if rc and mode=='rm':
            run('assign m:=md0:');run('assign m:=');assert 'MMS active' in run('mmsinit')
        assert 'RSX updated' in run('rsx load counter')
        assert '01 counter' in run('ticktest')
        if mode=='cm':assert b'MMS active' in t.data
        run('stat mem')
        for i in range(1,4):
            body=run('seed' if i==1 else 'again')
            assert re.search(str(i)+r'[-+][YN]DIR',body)
            assert 'DIR' in body and 'Resident RCP' in body
            assert ('64512' if k==63 else '62 KiB') in run('max62' if rc and k==62 else 'big')
        print('PASS',mode)
 finally:
    t.close()
    (log/(mode+'.txt')).write_bytes(t.data)
