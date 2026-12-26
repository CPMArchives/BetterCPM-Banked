"""Take a single dedicated slot from a disposable platform manifest at MMS startup."""
from pathlib import Path as P
import sys
rc=sys.argv[1]=='rc'
slot,old,port,app=(64,60,120,52) if rc else (16,3,21,1)
def edit(path,a,b):
    f=P(path)
    s=f.read_text()
    assert s.count(a)==1,a
    f.write_text(s.replace(a,b))
edit('size.py','META=60 if rc else 3',f'META={slot}')
edit('gen.py','constants=dict(META',f'meta={slot}\n constants=dict(META')
edit('gen.py','''LD A,{meta}
        OUT ({port}),A
        LD HL,RES
        LD DE,0200H
        LD BC,{len(data)+512}''',f'''CALL CLAIM
        JP C,FAILR
        CALL CLAIM
        JP NC,FAILR
        LD A,{old}
        OUT ({port}),A
        LD HL,RES
        LD DE,0200H
        LD BC,412
        LDIR
        LD HL,039CH
        LD DE,039DH
        LD BC,7267
        LD (HL),0A5H
        LDIR
        LD A,(SLOT)
        OUT ({port}),A
        LD HL,RES+412
        LD DE,039CH
        LD BC,{{len(data)+100}}''')
edit('gen.py','STUB:   DB',f'''CLAIM:  LD A,(FREEP)
        CP {slot}
        JR NZ,NONE
        LD (SLOT),A
        XOR A
        LD (FREEP),A
        RET
NONE:   SCF
        RET
FAILR:  HALT
FREEP:  DB {slot}
SLOT:   DB 0
STUB:   DB''')
edit('run.py'," put(b'WIDE    COM'",''' audit,_=assemble(w,'z80asm','audit',Path('audit.mac').read_text(),256)
 put(b'AUDIT   COM',audit)
 put(b'WIDE    COM' ''')
edit('run.py',"  print('PASS ABI'", """  run('audit','RECLAIM OK')
  print('PASS ABI'""")
P('audit.mac').write_text(f"""        ASEG
        ORG 0100H
        DI
        LD HL,BODY
        LD DE,0C000H
        LD BC,LAST-BODY
        LDIR
        CALL 0C000H
        EI
        RET NZ
        LD DE,OKMSG
        LD C,9
        JP 5
OKMSG:  DB 'RECLAIM OK',13,10,'$'
BODY:   LD A,{old}
        OUT ({port}),A
        LD HL,039CH
        LD BC,7268
LOOPR:  LD A,(HL)
        CP 0A5H
        JR NZ,HOME
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,LOOPR
HOME:   LD A,{app}
        OUT ({port}),A
        RET
LAST:   END
""")
# Move the whole dispatch body by 28 pages, keeping page-sensitive offsets.
edit('dispatch.mac','DISPATCH:', '        DS 020A3H-$,0\nDISPATCH:')
edit('gen.py',"sym['DATA0']+163","0x20a3")
edit('gen.py',"assert 1024+len(data)<=5632","assert 0x20a3+len(body)<=0x4000")
edit('gen.py',"data=data[:sym['DATA0']-1024]+bytes(163)+data[sym['DISPATCH']-1024:-1]+code",
"""body=data[sym['DISPATCH']-1024:-1]+code
 data=bytes(163)""")
if not rc:
    edit('gen.py',"data=data.ljust(0x11b8,b'\\0')+prep","data+=prep")
edit('gen.py','LD BC,{len(data)+100}',"""LD BC,263
        LDIR
        LD DE,015B8H
        LD BC,{len(data)-163}
        LD A,B
        OR C
        JR Z,NOPREP
        LDIR
NOPREP: LD DE,020A3H
        LD BC,{len(body)}""")
edit('gen.py',"Path('fdf.bin').read_bytes()+data","Path('fdf.bin').read_bytes()+data+body")
# The same initializer can also decline before any mapping or publication.
edit('gen.py','FAILR:  HALT','FAILR:  SCF\n        RET')
edit('gen.py',"install,_=asm('load'","install,lsym=asm('load'")
edit('gen.py'," labels='OWNER",''' empty=bytearray(install[:lsym['STUB']-0xc000])
 assert empty[-2:]==bytes([meta,0])
 empty[-2]=0
 fail,_=asm('noslot',origin(256)+f"""        DI
        LD HL,EMPTY
        LD DE,0C000H
        LD BC,{len(empty)}
        LDIR
        CALL 0C000H
        EI
        RET NC
        LD DE,MSG
        LD C,9
        JP 5
MSG:    DB 'NO SLOT',13,10,'$'
EMPTY:  DB 0""",256)
 Path('noslot.bin').write_bytes(fail[:-1]+empty)
 labels='OWNER''')
edit('run.py'," put(b'AUDIT   COM',audit)"," put(b'AUDIT   COM',audit)\n put(b'NOSLOT  COM',Path('noslot.bin').read_bytes())")
edit('run.py',"  run('detect','DISC unavailable')","  run('noslot','NO SLOT')\n  run('detect','DISC unavailable')")
