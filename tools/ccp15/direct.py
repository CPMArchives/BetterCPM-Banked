"""Run cooperating CPXs and seven optional services on the same boot."""
import os,sys,struct,time,subprocess,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from binascii import crc_hqx
from check_banked_cpx import Terminal,make_module,assemble,DISKDEFS,ide_header
from build_cpx_module import relocation_offsets
sys.path.insert(0,'sdk/banked')
import leaf

def fixture(w,letter,schema=1):
    def code(origin):
        src=f"""        ASEG
        ORG {origin}
        DS 8,0
        LD A,B
        CP 5
        JR NZ,MISS
        LD A,(DE)
        CP '{letter}'
        JR Z,HIT
MISS:   OR A
        RET
HIT:    LD HL,NAME
        LD DE,{schema}
        LD B,124
        CALL 03990H
        JR C,BAD
        INC (HL)
        LD A,(HL)
        LD DE,123
        ADD HL,DE
        INC (HL)
        CP (HL)
        JR NZ,BAD
        ADD A,'0'
        LD (NUM),A
        LD DE,MSG
        LD C,9
        CALL 5
        SCF
        RET
BAD:    LD E,'?'
        LD C,2
        CALL 5
        SCF
        RET
NAME:   DB '{letter}TEST   '
MSG:    DB '{letter}='
NUM:    DB '0','$'
        END"""
        return assemble(w,'z80asm','probe',src,origin)[0]
    data=code(32768)
    name=letter+'TEST'
    mod=bytearray(make_module(name=name,version=(1,schema),commands=[name],linked_base=32768,
        code=data,relocations=relocation_offsets(data,code(33025),257)))
    mod[4]=2
    mod.extend(b'BP'+bytes([2])+bytes(17))
    return mod+struct.pack('<H',crc_hqx(mod,65535))

def interrupted(w):
    code,labels=assemble(w,'z80asm','abort',"""        ASEG
        ORG 08000H
        DS 8,0
        OR A
        RET
INIT:   LD E,'!'
        LD C,2
        CALL 5
        LD C,0
        JP 5
        END
""",0x8000)
    raw=bytearray(make_module(name='ABORT',version=(1,0),commands=['ABORT'],linked_base=0x8000,
                              code=code,relocations=[],init_offset=labels['INIT']-0x8000))
    raw[4]=2
    raw.extend(b'BP\2\0'+bytes(16))
    return raw+struct.pack('<H',crc_hqx(raw,65535))

def run(root,lab,mode,machine,k):
    rc=machine=='romwbw'
    source=root/mode/(machine+'-'+k)/'drivers.img'
    print('source',hashlib.sha256(source.read_bytes()).hexdigest())
    with TemporaryDirectory() as td:
        w=Path(td)
        (w/'b').write_bytes(source.read_bytes())
        (w/'diskdefs').write_text(DISKDEFS)
        def put(name,data):
            (w/name).write_bytes(data)
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
        if os.getenv('CCP_BOUNDARY')=='1':
            from banked_mms import module
            put('BAD.VAR',bytes(128))
            assert mode in ('base','tc') and k=='63'
            for test in ('limits','blocks'):
                binary=module(w,test,0xc000)[0]
                put(test.upper()+'.COM',bytes.fromhex('f3210f011100c001')+
                    struct.pack('<H',len(binary))+bytes.fromhex('edb0c300c0')+binary)
        if os.getenv('CCP_HISTORY')=='1':
            query=Path(__file__).with_name('query.mac').read_text()
            items=["1,0,0,0,'????????'","2,0,0,0,'????????'","1,2,0,0,'RCP     '","1,1,0,0,'RCP     '"]
            for idx,req in enumerate(items):
                put(f'Q{idx}.COM',assemble(w,'z80asm',f'q{idx}',query.replace(items[0],req),256)[0])
        if os.getenv('CCP_STARTUP')=='1':
            # Observe initialization separately from inventory and lazy first keyboard use.
            from check_banked_cpx import fixture as startup_fixture
            subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw','b','0:RCP.CPX'],cwd=w,check=True)
            put('RCP.CPX',startup_fixture(w,'RCP',7))
        fault=os.environ.get('CCP_FAULT','')
        if fault:
            assert fault in ('missing','crc','both')
            stem='B2HI' if k=='63' else 'B2LO'
            for ext in (['SYS','BAK'] if fault=='both' else ['SYS']):
                file=stem+'.'+ext
                subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw','b','0:'+file],cwd=w,check=True)
                if fault=='crc':
                    put(file,bytes(8192))
        for ch in 'QUVW':put(ch+'TEST.CPX',fixture(w,ch))
        if os.getenv('CCP_INTERRUPTED')=='1' or os.getenv('CCP_SWAP')=='1':
            put('ABORT.CPX',interrupted(w))
        if os.getenv('CCP_ROLLBACK')=='1' or os.getenv('CCP_SWAP')=='1':
            from check_banked_cpx import fixture as legacy_fixture
            put('FAIL.CPX',legacy_fixture(w,'FAIL',4,True))
            # A command with the same stem must not launch after failed initialization.
            put('QTEST.COM',bytes.fromhex('110b010e09cd0500c30000')+b'COM LAUNCHED$')
        # Deliberately add stale 1.5 files only to the disposable test copy.
        old=Path(__file__).with_name('fixtures')/'retired-mini.mac'
        mini,_=assemble(w,'z80asm','retired',old.read_text(),0x298a)
        assert len(mini)==126
        record=mini+struct.pack('>H',crc_hqx(mini,65535))
        put('MINI.CCP',record)
        put('OTHER.CCP',record)
        put('BAD.CCP',bytes(128))
        put('NEW.CPX',fixture(w,'Q',2))
        def carrier(i):
            wide=i%2
            code=b'\x21'+struct.pack('<H',436 if wide else 52)+bytes.fromhex('7e83776f2600c9')
            name='TEST'+chr(65+i)
            return bytes(leaf.package(name,name[-1]*4,code,1,large=bool(wide)))
        put('ALL.RSG',leaf.group([carrier(i) for i in range(7)]))
        put('EXTRA.RSX',carrier(7))
        if rc:
            raw=(w/'b').read_bytes()
            (w/'session.ide').write_bytes(ide_header(raw)+raw)
            sim=lab/'RC2014/rc2014-usb'
            cmd=[str(sim),'-b','-8','-c','-R','-f','-r',str(lab/'RC2014/RCZ80_std.rom'),'-i','session.ide']
        else:
            (w/'disks/images').mkdir(parents=True)
            (w/'b').rename(w/'disks/drivea.dsk')
            sim=lab/'Banked-linear/cpmsim'
            cmd=[str(sim)]
        t=Terminal(sim,w,command=cmd)
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        def check(line,marker=''):
            i=len(t.data)
            t.type_command(line)
            t.expect(prompt,600 if rc else 15)
            out=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
            print(line.encode('unicode_escape').decode(),repr(out[:88]),flush=True)
            assert marker in out,(line,marker,out)
            return out
        try:
            if rc:
                t.expect(r'Boot \[H=Help\]:',120)
                time.sleep(.5)
                os.write(t.master,b'2')
                time.sleep(.3)
                os.write(t.master,b'\r')
            if fault:
                t.expect(('C' if fault=='crc' else 'O')+' B2 segment failed',700 if rc else 15)
                if fault=='both':
                    for _ in range(2):
                        t.expect('press a key to retry',600 if rc else 15)
                        os.write(t.master,b'x')
                    print('RETRY PASS',mode,machine,k)
                    return
                print('fallback',fault)
            if os.getenv('CCP_DUAL')=='1':
                assert rc
                t.expect('Enter = auto',600)
                os.write(t.master,b'6' if k=='62' else b'\r')
                t.expect('62K / manual' if k=='62' else '63K / qualified RCZ80',180)
            t.expect(prompt,700 if rc else 15)
            if os.getenv('CCP_STARTUP')=='1':
                before=bytes(t.data[:t.cursor])
                print('startup',repr(before[-350:]))
                assert b'7g' in before and b'CPX?' not in before
                check('rcp','@')
                print('STARTUP PASS',mode,machine,k)
                return
            if rc and k=='63' and mode!='plain':
                check('assign m:=md0:','MD0')
                check('assign m:=')
                check('mmsinit','MMS active')
            check('cpx list','RCP.CPX')
            if os.getenv('CCP_BOUNDARY')=='1':
                check('blocks','QC PASS')
                check('limits','QC PASS')
                # Pace control keys as well as printable bytes on the finite UART.
                for line,answer in ((b'echo casX\x08e','case'),(b'echo nope\x18echo Reset','Reset')):
                    typed=b''
                    for key in line:
                        os.write(t.master,bytes([key]))
                        typed=typed[:-1] if key==8 else b'' if key==24 else typed+bytes([key])
                        t.expect(r'\rA0 \[ROOT\]> '+typed.decode()+r' *\rA0 \[ROOT\]> '+typed.decode(),60)
                    os.write(t.master,b'\r')
                    t.expect(r'\n'+answer+r'\r',60)
                    t.expect(prompt,60)
                    print('edit',repr(line),answer)
                check('var a=First')
                check('alias greeting=echo Hi')
                check('var /save trial')
                check('epush')
                check('var /clear')
                check('ccp mini','?')
                check('var /load trial')
                check('greeting %A%','Hi First')
                check('var b=Second')
                check('var /merge trial')
                check('echo %A% %B%','First Second')
                check('var /load bad','VAR file invalid.')
                check('echo %A% %B%','First Second')
                check('epop')
                check('var b','VAR undefined.')
                check('greeting %A%','Hi First')
                check('ccp default','?')
                check('blocks','QC PASS')
                print('BOUNDARY PASS',mode,machine,k)
                return
            if os.getenv('CCP_HISTORY')=='1':
                # Replay PR 108 against its Standard result, including each returned byte.
                check('q0','01010000005243502020202020')
                check('q1','FF020000003F3F3F3F3F3F3F3F')
                check('q2','00010200005243502020202020')
                check('q0','00010000003F3F3F3F3F3F3F3F')
                check('dir /ver','DIR 1.0 (018-dev)')
                check('q3','00010100005243502020202020')
                check('q0','01010000005243502020202020')
                check('dir /ver','DIR 1.0 (021-dev, Resident RCP)')
                print('HISTORY PASS',mode,machine,k)
                return
            if os.getenv('CCP_SWAP')=='1':
                for ch in 'quv':
                    check('cpx load '+ch+'test')
                    check(ch+'test',ch.upper()+'=1')
                check('cpx swap2 missing','CPX unavailable')
                check('cpx swap2 utest','CPX unavailable')
                check('cpx swap2 fail')
                check('qtest','CPX load rolled back')
                check('qtest','Q=2')
                check('cpx swap2 abort')
                check('qtest','!')
                check('cpx list','QTEST.CPX')
                check('qtest','Q=3')
                check('cpx swap2 wtest')
                check('wtest','W=1')
                names=check('cpx list','WTEST.CPX')
                assert 'QTEST.CPX' not in names and names.index('WTEST.CPX')<names.index('UTEST.CPX')
                check('big','64512' if k=='63' else '62 KiB')
                check('utest','U=2')
                check('vtest','V=2')
                check('wtest','W=2')
                check('cpx swap2 qtest')
                check('qtest','Q=1')
                print('SWAP PASS',mode,machine,k)
                return
            if os.getenv('CCP_INTERRUPTED')=='1':
                check('cpx load qtest')
                check('qtest','Q=1')
                check('cpx load abort')
                check('qtest','!')
                check('echo ok','ok')
                listing=check('cpx list','QTEST.CPX')
                assert 'CPX load rolled back' in listing and 'ABORT.CPX' not in listing
                check('qtest','Q=2')
                check('dir /ver','Resident RCP')
                print('INTERRUPTED PASS',mode,machine,k)
                return
            if os.getenv('CCP_DUAL')=='1':
                check('var keep=Dual')
                check('epush')
                check('ccp mini','?')
                check('max62' if k=='62' else 'big','62 KiB' if k=='62' else '64512')
                check('over62' if k=='62' else 'over','FILE WILL NOT FIT')
                check('epop')
                check('echo %KEEP%','Dual')
                check('ccp default','?')
                check('dir /ver','Resident RCP')
                print('DUAL PASS',mode,machine,k)
                return
            if os.getenv('CCP_SESSION')=='1':
                check('ndr work a1:','updated')
                check('path a1: a0:','A1:[WORK] | A0:[ROOT]')
                check('alias echo=blocked','VAR invalid')
                check('var keep=Retained')
                check('alias hello=echo AliasWorks')
                oldprompt=prompt
                prompt=r'\rA0 \[TEST\]>  \rA0 \[TEST\]> '
                check('prompt A0 [TEST]>')
                check('echo priorONE','priorONE')
                check('ccp mini','?')
                os.write(t.master,b'\x0b')
                t.expect(r'\rA0 \[TEST\]> ccp mini',120)
                os.write(t.master,b'\x0b')
                t.expect(r'\rA0 \[TEST\]> echo priorONE',120)
                os.write(t.master,b'\r')
                t.expect(r'\npriorONE',120)
                t.expect(prompt,120)
                print('history survived retired command')
                check('echo %KEEP%','Retained')
                check('alias var=blocked','VAR invalid')
                check('hello','AliasWorks')
                check('path','A1:[WORK] | A0:[ROOT]')
                check('ndr','WORK     A1:')
                check('ccp missing','?')
                check('echo after','after')
                check('ccp default','?')
                check('path','A1:[WORK] | A0:[ROOT]')
                check('hello','AliasWorks')
                prompt=oldprompt
                check('prompt')
                print('SESSION PASS',mode,machine,k)
                return
            if os.getenv('CCP_INTEGRATION')=='1':
                check('rsx load shell','RSX updated')
                check('var keep=Shared')
                check('epush')
                check('ccp mini','?')
                check('config /assoc txt c type','Association saved')
                check('banked.txt','CONFIG /SHOW')
                menu=r'Menu \(number, P pause, X exit\) '
                files=r'Files \(number, P pause, X exit\) '
                def key(byte,marker):
                    os.write(t.master,byte)
                    t.expect(marker,150 if rc else 10)
                    print('key',byte)
                t.type_command('menu')
                t.expect(menu,150 if rc else 10)
                key(b'1',files)
                key(b'p',prompt)
                check('rsx unload shll','RSX rejected')
                check('echo %KEEP%','Shared')
                check('var keep=Child')
                t.type_command('wake')
                t.expect(files,150 if rc else 10)
                key(b'x',menu)
                key(b'x',prompt)
                check('epop')
                check('echo %KEEP%','Shared')
                check('ccp default','?')
                check('dir /ver','Resident RCP')
                if mode=='tc':
                    check('monitor','Basic console')
                    for cmd in ('monitor ansi','monitor'):
                        t.type_command(cmd)
                        t.expect(r'ANSI console, TCAP 2\.0',180)
                        t.expect(r'A0 \[ROOT\]> ',60)
                        print(cmd,'ANSI console, TCAP 2.0')
                    t.type_command('monitor basic')
                    t.expect('Basic console',180)
                    t.expect(prompt,60)
                    check('monitor','Basic console')
                print('INTEGRATION PASS',mode,machine,k)
                return
            if os.getenv('CCP_ROLLBACK')=='1':
                check('cpx load qtest')
                check('qtest','Q=1')
                check('cpx load fail')
                failure=check('qtest','CPX load rolled back')
                assert '?' not in failure and 'COM LAUNCHED' not in failure
                assert 'FAIL.CPX' not in check('cpx list','QTEST.CPX')
                check('qtest','Q=2')
                check('cpx load utest')
                check('utest','U=1')
                check('cpx load vtest')
                check('vtest','V=1')
                check('big','64512' if k=='63' else '62 KiB')
                check('qtest','Q=3')
                check('cpx unload qtest')
                check('qtest','COM LAUNCHED')
                print('ROLLBACK PASS',mode,machine,k)
                return
            if os.environ.get('CCP_STACKS')=='1':
                def location(command,user):
                    t.type_command(command)
                    t.expect(r'\rA'+str(user)+r'[^\r\n]*>  \rA'+str(user)+r'[^\r\n]*> ',120)
                    print(command,'A'+str(user))
                check('epop','Stack empty')
                check('pop','Stack empty')
                check('var keep=Outer')
                check('alias hello=echo Alpha')
                check('epush')
                check('push')
                check('var keep=Inner')
                check('alias hello=echo Beta')
                check('epush')
                check('epush','Stack full')
                check('var /clear')
                check('ccp mini','?')
                check('big','64512' if k=='63' else '62 KiB')
                location('1:',1)
                location('push',1)
                location('2:',2)
                location('epop',2)
                location('pop',1)
                location('pop',0)
                check('echo %KEEP%','Inner')
                check('hello','Beta')
                check('ccp default','?')
                check('epop')
                check('echo %KEEP%','Outer')
                check('hello','Alpha')
                check('epop','Stack empty')
                for _ in range(8): check('push')
                check('push','Stack full')
                for _ in range(8): check('pop')
                check('pop','Stack empty')
                print('STACK PASS',mode,machine,k)
                return
            if os.environ.get('CCP_LIMITS')=='1':
                check('over','FILE WILL NOT FIT')
                check('ccp mini','?')
                check('over','FILE WILL NOT FIT')
                check('echo recovered','recovered')
                print('LIMIT PASS',mode,machine,k)
                return
            check('rsx all.rsg','RSX updated')
            check('rsx extra.rsx','RSX rejected')
            for ch in 'quv':
                check('cpx load '+ch+'test')
                check(ch+'test',ch.upper()+'=1')
            check('cpx load wtest','CPX profile error')
            assert 'WTEST' not in check('cpx list','VTEST.CPX')
            check('cpx load missing','CPX unavailable')
            check('var keep=Retained')
            check('alias hello=echo AliasWorks')
            check('var /save sess.var')
            check('var keep=Changed')
            check('var other=Present')
            check('ccp mini','?')
            check('echo %KEEP%','Changed')
            check('var /merge sess.var')
            check('echo %OTHER%','Present')
            check('echo %KEEP%','Retained')
            check('var /clear')
            check('var /load sess.var')
            check('echo %KEEP%','Retained')
            check('path','ROOT')
            check('ndr','ROOT')
            check('hello','AliasWorks')
            check('ccp bad','?')
            check('ccp missing','?')
            check('ccp other','?')
            check('show test','?')
            check('echo test','test')
            check('big','64512' if k=='63' else '62 KiB')
            check('echo %KEEP%','Retained')
            check('qtest','Q=2')
            check('ccp default','?')
            check('echo %KEEP%','Retained')
            check('hello','AliasWorks')
            check('cpx unload qtest')
            check('utest','U=2')
            check('vtest','V=2')
            check('cpx load qtest')
            check('qtest','Q=1')
            check('pip qtest.cpx=new.cpx')
            check('qtest','Q=1')
            check('utest','U=3')
            check('rsx list','GGGG')
            check('dir /ver','Resident RCP')
            check('echo priorONE','priorONE')
            check('echo priorTWO','priorTWO')
            i=len(t.data)
            for key in b'\x0b\x0b\x0a':
                os.write(t.master,bytes([key]))
                t.expect(r'\rA0 \[ROOT\]> [^\r\n]*\rA0 \[ROOT\]> ',60)
            os.write(t.master,b'\r')
            t.expect(prompt,180)
            reply=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].split('A0 [ROOT]>')[0].strip()
            print('history',repr(reply))
            assert reply=='priorTWO'
            print('PASS',mode,machine,k)
        finally:
            t.close()
if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]),Path(sys.argv[2]).resolve(),*sys.argv[3:])
