from pathlib import Path as P
import sys
mode=sys.argv[2]
p=P('run.py')
s=p.read_text()
s=s.replace(" print('pages',",''' snap,_=assemble(w,'z80asm','snapshot',"""        ASEG
        ORG 0100H
        LD HL,0FD00H
        LD DE,09000H
        LD BC,768
        LDIR
        LD HL,0
        LD BC,128
        LDIR
        LD DE,FCB
        LD C,15
        CALL 5
        LD HL,09000H
AGAIN:  PUSH HL
        EX DE,HL
        LD C,26
        CALL 5
        LD DE,FCB
        LD C,21
        CALL 5
        POP HL
        LD DE,128
        ADD HL,DE
        LD A,H
        CP 094H
        JR NZ,AGAIN
        LD DE,FCB
        LD C,16
        CALL 5
        LD DE,MSG
        LD C,9
        CALL 5
        JP 0
MSG:    DB 'SNAP OK$'
FCB:    DB 0,'STATE   BIN'
        DS 24,0
        END
""",256)
 put(b'STATE   BIN',bytes(1024))
 put(b'SNAP    COM',snap)
 print('pages', ''')
s=s[:s.index('  for n in range(2):')]+'''  run('snap','SNAP OK')
  disk=(w/('test.ide' if rc else 'disks/drivea.dsk')).read_bytes()
  j=next(j for j in range(directory,off,32) if disk[j+1:j+12]==b'STATE   BIN')
  start=directory+4096*int.from_bytes(disk[j+16:j+18],'little')
  Path('state.bin').write_bytes(disk[start:start+896])
'''+s[s.rindex(' finally:'):]
p.write_text(s)
