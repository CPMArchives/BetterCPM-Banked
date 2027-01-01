import os
from pathlib import Path
from test_z80pack_sysgen_install import session
from build_cpx_module import make_module,relocation_offsets
from tempfile import TemporaryDirectory
import subprocess,shutil
src=Path(os.environ['STD_IMAGES']).resolve()
build=Path(os.environ['STD_BUILD']).resolve()
sim=Path(os.environ['STD_SIM'])
with TemporaryDirectory() as temp:
 w=Path(temp)
 (w/'disks').mkdir()
 shutil.copy(src/'diskdefs',w)
 a=w/'disks/drivea.dsk'
 shutil.copy(next(src.glob('*Distribution*')),a)
 for x in 'bcd':shutil.copy(next(src.glob('*Work*')),w/f'disks/drive{x}.dsk')
 def code(o):
    (w/'q.mac').write_text(f"""        ASEG
        ORG {o}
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
        LD C,182
        LD DE,REQ
        CALL 5
        OR A
        JR NZ,ERROR
        LD HL,(REQ+12)
        LD DE,MUT
        CALL ENTER
        OR A
        JR NZ,ERROR
        LD HL,(REQ+12)
        LD DE,GET
        CALL ENTER
        LD A,(GET+4)
        ADD A,'0'
        LD E,A
        JR PRINT
ERROR:  LD E,'?'
PRINT:  LD C,2
        CALL 5
        SCF
        RET
ENTER:  JP (HL)
MISS:   OR A
        RET
COUNT:  DB '0'
REQ:    DB 1,20,0,0,'STAT',1,0
        DS 10,0
MUT:    DB 1,16,1
        DS 13,0
GET:    DB 1,16,2
        DS 13,0
        END
""")
    subprocess.run(['z80asm','-fb','-oq.bin','q.mac'],cwd=w,check=True)
    return (w/'q.bin').read_bytes()
 data=code(32768)
 (w/'QTEST.CPX').write_bytes(make_module(name='QTEST',version=(1,0),commands=['QTEST'],linked_base=32768,code=data,relocations=relocation_offsets(data,code(33025),257)))
 import binascii,struct
 q=w/'QTEST.CPX'
 raw=bytearray(q.read_bytes())
 raw[4]=2
 raw.extend(b'BP'+bytes([2])+bytes(17))
 q.write_bytes(raw+struct.pack('<H',binascii.crc_hqx(raw,65535)))
 import sys
 rom='rom' in sys.argv
 base=Path(os.environ['PROFILES']).resolve()
 profile=base/('romwbw-hbios/romwbw' if rom else 'cpmsim-fullram/z80pack')/'build'
 if rom:
    a=w/'system.img'
    shutil.copy(profile/'romwbw/system.img',a)
    shutil.copy(profile/'romwbw/diskdefs',w)
 # A large COM, with a marker at the start and a known last byte.
 (w/'LARGE.COM').write_bytes(bytes.fromhex('3affdafe5ac200001113010e09cd0500c30000')+b'LOADED$'+bytes(55808-27)+b'Z')
 for f in [profile/'rsx/STATEFUL.RSX',build/'utilities/STATTST.COM',q,w/'LARGE.COM']:
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw' if rom else 'bettercpm-default',a if rom or f.name!='LARGE.COM' else w/'disks/driveb.dsk',f,'0:'+f.name],cwd=w,check=True)
 cmds=['STAT MEM','RSX LOAD STATEFUL','STATTST I','CPX LOAD QTEST','QTEST','QTEST','LARGE' if rom else 'B:LARGE','QTEST','STATTST C','CPX UNLOAD QTEST','CPX LOAD QTEST','QTEST','STAT MEM','RSX UNLOAD STATEFUL','STAT MEM']
 if not rom:
    t=session(sim,w/'disks',[(x.encode()+b'\r',b'A0>_ ',10) for x in cmds],Path('flat.txt'))
 else:
    from test_romwbw_system import Terminal
    platform=(Path(os.environ['LAB'])/'RomWBW').resolve()
    sim=platform/'romwbw_emu'
    term=Terminal(sim,w,command=[str(sim),'--romwbw='+str(platform/'emu_avw.rom'),'--disk0='+str(a),'--boot=2','--no-config','--strict-io','--max-instructions=2000000000'])
    try:
        term.prompt()
        for c in cmds:term.send(c)
    finally:
        t=term.data
        Path('rom.txt').write_bytes(t)
        term.close()
 print([x for x in t.replace(b'\r',b'\n').splitlines() if x and not x.startswith(b'A0>')][-24:])

 rows=bytes(t).replace(b'\r',b'\n').splitlines()
 assert [v for v in rows if v in [b'11',b'22',b'13',b'14',b'LOADED',b'STATEFUL INIT PASS',b'STATEFUL CHECK PASS']]==[b'STATEFUL INIT PASS',b'11',b'22',b'LOADED',b'13',b'STATEFUL CHECK PASS',b'14']
 assert [v for v in rows if v.startswith(b'Maximum loadable COM:')]==[('Maximum loadable COM: %d bytes'%n).encode() for n in (57344,55808,57344)]
