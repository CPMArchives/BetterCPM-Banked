"""Compare two live drive rows created by the old and tagged compilers."""
from pathlib import Path as P
from check_banked_calls import assemble
from tempfile import TemporaryDirectory

v=P('probe.mac').read_text()
s=v[:v.index('        LD IX,1')]+'''        CALL 0B000H
        LD HL,0B100H
        LD DE,0B180H
        LD B,96
        CALL MATCH
        JR NZ,BAD
        LD A,(HL)
        INC HL
        OR (HL)
        JR NZ,BAD
        INC HL
        LD A,(082H)
        SUB '0'
        LD C,A
        LD A,(DE)
        CP C
        JR NZ,BAD
        INC DE
        LD A,(DE)
        CP 0D1H
        JR NZ,BAD
        INC DE
        LD B,30
        CALL MATCH
        JR NZ,BAD
        LD DE,GOOD
        JR EXIT
MATCH:  LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DJNZ MATCH
        RET
BAD:    LD DE,FAIL
EXIT:   LD A,202
        OUT (115),A
        LD C,9
        CALL 5
        JP 0
GOOD:   DB 'ROWS SAME$'
FAIL:   DB 'ROWS DIFFER$'
'''+v[v.index('BRIDGE:'):v.index('LAST:')].replace('        CALL 512','''        LD HL,03180H
        LD DE,0B100H
        LD BC,128
        LDIR
        LD HL,03880H
        LD BC,128
        LDIR''')+'LAST:\n        END\n'
with TemporaryDirectory() as tmp:
 P('vectors.bin').write_bytes(assemble(P(tmp),'z80asm','compare',s,256)[0])
p=P('run.py')
r=p.read_text()
r=r[:r.index('  for n in range(2):')]+'''  device='usb0' if rc else 'host'
  for fmt,base in [('mmf045','0'),('mmf046','0'),('mmf055','1'),('ibm3740','1'),('mmi008','1')]:
   run('config /set b '+device+' '+fmt,'Drive changed')
   run('cfgids /set p '+device+' '+fmt,'Drive changed')
   run('vectors '+base,'ROWS SAME')
  assert t.data.count(b'ROWS SAME')==5
  print('PASS compare',tag,flush=True)
'''+r[r.rindex(' finally:'):]
p.write_text(r)
