"""Build RSX 2.0 providers for the selected emulated device profile."""
from pathlib import Path
import sys,subprocess,shutil,re
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'src/banked/drivers'
def publish(out,profile,report,*,plain=False):
    from check_banked_calls import assemble
    from romwbw_media import DISKDEFS
    sys.path.insert(0,str(ROOT/'sdk/banked'))
    import leaf
    parts=report['components']
    high=profile.endswith('-63')
    rc=profile.startswith('romwbw')
    if report['common']!=256+1024*int(profile[-2:]):
        raise ValueError('Unexpected TPA')
    # 11B8h is reserved even when the optional reader is absent.
    for key in ('menu','rawread','rawkey','question','full','queued','queuekey'):
        part=parts[key]
        if part['address']<0x1200 and part['address']+part['size']>0x11b8:
            raise ValueError('Optional shell reader overlaps '+key)
    raw=(out/'complete.img').read_bytes()
    moves=list(re.finditer(rb'\x11\xe8\x13\x01(..)\xed\xb0\x21..\x11(..)\x01(..)\xed\xb0',raw,re.S))
    if plain and (not high or 'mms-fixed' in parts):
        raise ValueError('Expected a plain 63K image')
    if len(moves)!=int(high and not plain):raise ValueError('Unknown MMS installer')
    for move in moves:
        n,a,b=[int.from_bytes(x,'little') for x in move.groups()]
        if (n,a,b)!=((24,0x12d8,35) if rc else (20,0x12f4,12)):
            raise ValueError('MMS overlay changed')
        for lo,length in ((0x13e8,n),(a,b)):
            for key in 'waiter budget control preflight transport gateway fifo menu legacy replay rawread rawkey question full queued queuekey'.split():
                part=parts[key]
                if part['address']<lo+length and part['address']+part['size']>lo:
                    raise ValueError('MMS writes into '+key)
    work=out/'providers'
    work.mkdir()
    (work/'diskdefs').write_text(DISKDEFS)
    disk=work/'drivers.img'
    disk.write_bytes(raw)
    def put(name,data):
        (work/name).write_bytes(data)
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',disk.name,name,'0:'+name],cwd=work,check=True)
    def package(name,row,mask,source,check=''):
        code=(D/(source+'.inc')).read_text().format(unit=parts['policy']['unit'])
        body=f"""        ASEG
        ORG 0
KINDIO EQU {parts['printer']['kindio']}
        JR PUBLIC
        DB 'DR',1,{row}
        JR INIT
        NOP
        JR UNDO
        NOP
PUBLIC: LD HL,436
        JR START
UNDO:   RET
INIT:   LD A,({parts['driver-register']['symbols']['LEASE']})
        CP {row.split(',')[1]}
        JR NZ,FAILED
{check}
        LD A,{mask}
        RET
FAILED: XOR A
        RET
START:
{code}
        END
"""
        payload=assemble(work,'z80asm',name,body,0)[0]
        put(name+'.rsx',leaf.package(name.upper(),name.upper(),payload,17,large=True,caps=0xdaad))
    put('dvr.com',assemble(work,'z80asm','route',(D/'route.mac').read_text(),256)[0])
    package('time','1,192,1,1,1',1,'rtc-romwbw-63' if rc and high else 'rtc-romwbw' if rc else 'rtc-cpmsim',
            '        LD A,(IX+0)\n        CP 64\n        JR NC,FAILED' if rc and high else '')
    if rc:
        package('ctch','3,136,4,15,4',8,'ctc')
        alternate=work/'sio.img'
        shutil.copyfile(disk,alternate)
        disk=alternate
        # EmulatorKit SIO B RR0 has DCD and CTS set. Mirrored ACIA
        # status never sets DCD here, even during RX overrun.
        package('siob','2,160,4,3,3',2,'serial',
                '        IN A,(082H)\n        AND 0F8H\n        CP 028H\n        JR NZ,FAILED')
    else:
        package('port','2,160,4,3,3',3,'ports')
