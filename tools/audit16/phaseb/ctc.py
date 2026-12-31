"""Disposable loader-only guest fixture. No firmware changes. Default reader only."""
import subprocess,sys,struct,time,os,json
from pathlib import Path
from tempfile import TemporaryDirectory
from binascii import crc_hqx
from check_banked_cpx import Terminal,ide_header,DISKDEFS,assemble,make_module
from build_cpx_module import relocation_offsets

sim,rom,media=map(lambda q:Path(q).resolve(),sys.argv[1:4])
# The test exclusively owns the inactive 1.5 reader staging buffer in Bank 0.
# Start CTC at LOAD. Stop before mapping the application. The IM2 table and ISR are preloaded
# in common RAM and repeated byte-for-byte inside the disposable BIG fixture.
def run(w,k,rate):
 d=(media/f'base/romwbw-{k}/drivers.img').read_bytes()
 core=d[32640:]
 assert core[0x1909:0x190c]==bytes.fromhex('c39619')
 assert core[0x1996:0x1999]==bytes.fromhex('310074')
 assert core[0x1bf:0x1c2]==bytes.fromhex('c30619')
 def asm(tag,addr,body):
  return assemble(w,'z80asm',tag,f'        ASEG\n        ORG {addr}\n'+body+'\n        END\n',addr)[0]
 start=asm('start',0x298a,f"""        LD SP,07400H
        DI
        LD A,I
        LD (02A00H),A
        LD A,0A0H
        LD I,A
        IM 2
        XOR A
        LD (02A01H),A
        OUT (088H),A
        LD A,0C7H
        OUT (08BH),A
        LD A,2
        OUT (08BH),A
        LD A,027H
        OUT (08AH),A
        LD A,{rate}
        OUT (08AH),A
        JP 01999H""")
 stop=asm('stop',0x29d0,"""        DI
        LD A,3
        OUT (08BH),A
        OUT (08AH),A
        IM 1
        LD A,(02A00H)
        LD I,A
        LD HL,00031H
        LD (01996H),HL
        LD A,074H
        LD (01998H),A
        LD HL,01906H
        LD (01C0H),HL
        JP 01906H""")
 # A write in the ISR would invalidate the COM destination readback.
 shared=bytes.fromhex('10a0')+bytes(8)+bytes.fromhex('fbed4d')
 code=start.ljust(70,b'\0')+stop
 assert len(code)<118
 def guest(origin):
  return asm('fixture',origin,"""        DS 8,0
        LD A,B
        CP 3
        JR NZ,MISS
        LD HL,KEY
        LD B,3
NEXT:   LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC HL
        INC DE
        DJNZ NEXT
        LD HL,SHARED
        LD DE,0A006H
        LD BC,13
        LDIR
        LD HL,DATA
        LD DE,0298AH
        LD BC,"""+str(len(code))+"""
        LDIR
        LD A,0C3H
        LD (01996H),A
        LD HL,0298AH
        LD (01997H),HL
        LD HL,029D0H
        LD (01C0H),HL
        SCF
        RET
MISS:   OR A
        RET
KEY:    DB 'ARM'
SHARED: DB 16,160,0,0,0,0,0,0,0,0,251,237,77
DATA:   DB """+'\n        DB '.join(','.join(map(str,code[i:i+12])) for i in range(0,len(code),12)))
 data=guest(32768)
 assert data.endswith(code)
 raw=bytearray(make_module(name='TIMER',version=(1,0),commands=['ARM'],linked_base=32768,code=data,
     relocations=relocation_offsets(data,guest(33025),257)))
 raw[4]=2
 raw.extend(b'BP'+bytes([2])+bytes(17))
 (w/'TIMER.CPX').write_bytes(raw+struct.pack('<H',crc_hqx(raw,65535)))
 (w/'diskdefs').write_text(DISKDEFS)
 (w/'disk').write_bytes(d)
 subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','TIMER.CPX','0:TIMER.CPX'],cwd=w,check=True)
 def cpm(tool,*args):
  subprocess.run([tool,'-T','raw','-f','bettercpm-romwbw','disk',*args],cwd=w,check=True)
 # Independent maximum COM. A standard BIG byte-pattern test would
 # correctly reject the inserted IM2 table. Run unmodified BIG separately.
 bound=0xfd00 if k==63 else 0xf900
 main=asm('extent',256,f"""        LD HL,(6)
        LD DE,{bound}
        OR A
        SBC HL,DE
        JR NZ,BAD
        LD A,({bound-1})
        CP 05AH
        JR NZ,BAD
        LD HL,(0A006H)
        LD DE,0A010H
        OR A
        SBC HL,DE
        JR NZ,BAD
        LD DE,OK
        JR PRINT
BAD:    LD DE,ERR
PRINT:  LD C,9
        CALL 5
        RET
OK:     DB 'TIMER EXTENT PASS$'
ERR:    DB 'TIMER EXTENT FAIL$'""")
 big=bytearray(main.ljust(bound-256,b'Z'))
 big[0x9f06:0x9f06+len(shared)]=shared
 (w/'extent').write_bytes(big)
 cpm('cpmcp','extent','0:extent.com')
 data=(w/'disk').read_bytes()
 (w/'guest.ide').write_bytes(ide_header(data)+data)
 t=Terminal(sim,w,command=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom),'-i','guest.ide'])
 prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
 try:
  t.expect(r'Boot \[H=Help\]:',120)
  time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,240)
  for cmd in ('cpx unload rcp','cpx load timer','cpx list','arm','extent','echo recovered'):
   i=t.cursor;t.type_command(cmd);t.expect(prompt,100)
   reply=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1]
   assert '?' not in reply and 'BAD INT' not in t.data.decode('latin1').upper(),reply
   if cmd=='extent':assert 'TIMER EXTENT PASS' in reply,reply
   if cmd=='echo recovered':assert 'recovered' in reply
 finally:
  t.close()
  if (w/'ctc.log').exists():Path(f'{sys.argv[4]}-{k}-{rate}.log').write_bytes((w/'ctc.log').read_bytes())
 lines=(w/'ctc.log').read_text().splitlines()
 Path(f'{sys.argv[4]}-{k}-{rate}.log').write_text('\n'.join(lines)+'\n')
 assert any(x.startswith('C ') for x in lines),lines[:8]
 print(k,rate,len(lines),flush=True)
for k in ((63,) if '--quick' in sys.argv else (63,62)):
 for rate in (144,29):
  with TemporaryDirectory(dir='/tmp') as temp:run(Path(temp),k,rate)
