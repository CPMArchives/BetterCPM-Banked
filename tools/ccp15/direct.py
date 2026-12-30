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
            print(line,repr(out[:88]),flush=True)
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
            t.expect(prompt,700 if rc else 15)
            if rc and k=='63' and mode!='plain':
                check('assign m:=md0:','MD0')
                check('assign m:=')
                check('mmsinit','MMS active')
            check('cpx list','RCP.CPX')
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
                check('ccp mini','CCP active')
                check('big','64512' if k=='63' else '62 KiB')
                location('1:',1)
                location('push',1)
                location('2:',2)
                location('epop',2)
                location('pop',1)
                location('pop',0)
                check('show %KEEP%','Inner')
                check('hello','Beta')
                check('ccp default','Default CCP')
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
                check('ccp mini','CCP active')
                check('over','FILE WILL NOT FIT')
                check('show recovered','recovered')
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
            check('ccp mini','CCP active')
            check('show %KEEP%','Changed')
            check('var /merge sess.var')
            check('show %OTHER%','Present')
            check('show %KEEP%','Retained')
            check('var /clear')
            check('var /load sess.var')
            check('show %KEEP%','Retained')
            check('path','ROOT')
            check('ndr','ROOT')
            check('hello','AliasWorks')
            check('ccp bad','CCP refused')
            check('ccp missing','CCP refused')
            check('show test','test')
            check('big','64512' if k=='63' else '62 KiB')
            check('show %KEEP%','Retained')
            check('qtest','Q=2')
            check('ccp default','Default CCP')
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
