"""Isolated Q10.1. No change to the shipping image."""
from pathlib import Path as P
import sys
d=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
mode=sys.argv[2]
if mode=='snap':
 exec((d/'snapshot.py').read_text())
 sys.exit()
assert mode in ('trial','bound')
def edit(p,old,new,num=1):
 f=P(p)
 s=f.read_text()
 assert s.count(old)==num,(old,s.count(old))
 f.write_text(s.replace(old,new))
f='dispatch.mac'
original=P(f).read_text()
first=P('hi.mac').read_text()
edit(f,'OLDX:   DW 0','OLDX:   DW 0\nOLDOS:  DW 0')
# Both controlled exit routes save the original jump. Only OPEN changes it.
edit(f,'        LD HL,(0FD07H)','''        LD HL,(0FD01H)
        LD (OLDOS),HL
        LD HL,(0FD07H)''',2)
edit(f,'        LD HL,OVERLAY\n        LD (0FD07H),HL','''        LD HL,GATE
        LD (0FD01H),HL
        LD HL,OVERLAY
        LD (0FD07H),HL''')
edit(f,'        LD HL,(OLDX)','''        LD HL,(OLDOS)
        LD (0FD01H),HL
        LD HL,(OLDX)''',2)
edit(f,'LOCKED: LD A,C\n        CP 16','''LOCKED: LD A,C
        CP 190
        JR NZ,BUSY
        LD A,B
        CP 14''')
# Use the 412-byte mapper with the full original twenty-format client.
src=(d.parent/'mmsids/stride.py').read_text()
exec(src[:src.index("v=P('vectors.mac')")]+src[src.index('with TemporaryDirectory()'):src.index(" P('vectors.bin').write")],{'__file__':str(d.parent/'mmsids/stride.py')})
h='hi.mac'
edit(h,'REGULAR:\n','REGULAR:\n        CALL SAVEOS\n        RET C\n')
edit(h,'LIMITS: LD C,15','LIMITS: CALL SAVEOS\n        RET C\n        LD C,15')
edit(h,'        LD C,16\n        CALL ENTERH\n        JR NC,HALTED','''        CALL DIRECT
        JR NC,HALTED''')
edit(h,'        LD C,16\n        CALL ENTERH\n        RET C','''        LD BC,0DBEH
        CALL ROUTE
        JR NC,HALTED
        CALL RELEASE
        RET C''')
edit(h,'        LD C,16\n        JP ENTERH','        JP RELEASE')
edit(h,'        LD C,16\n        CALL ENTERH\n        SCF','        CALL DIRECT\n        SCF')
with P(h).open('a') as out:
 out.write((d/'check.mac').read_text().replace('EXPECTED', '0FD9AH' if rc else '0FE90H'))
if mode=='bound':
 edit(f,'LD DE,OVERLAY\n        LD BC,6\n','LD DE,OVERLAY\n        LD BC,12\n')
 edit(f,'LD HL,GATE\n        LD (0FD01H),HL','LD HL,OVERLAY+6\n        LD (0FD01H),HL')
 edit(f,'ENTRYX: LD HL,RECOVER\n        JP GATE','''ENTRYX: LD HL,RECOVER
        JP GATE
        LD HL,DISPATCH
        JP GATE''')
 edit(h,'ROUTE:  LD HL,DISPATCH','ROUTE:  LD HL,0FFFFH')
 edit(h,'LD DE,GATE','LD DE,OVERLAY+6')
 edit(h,'        LD BC,0DBEH','''        LD BC,0EBDH
        CALL ROUTE
        JR NC,HALTED
        LD BC,0DBEH''')
if sys.argv[3]=='repeat':
 edit(h,'REGULAR:\n','REGULAR:\n        CALL REPEATG\n        RET C\n')
 with P(h).open('a') as out:out.write((d/'repeat.mac').read_text())
 p=P('run.py')
 r=p.read_text()
 r=r[:r.index('  for n in range(2):')]+"""  run('mmsmix')
  run('mmsdrain')
  run('q5check','MMS PASS')
  run('big','PASS 64512')
  print('PASS stress',tag,flush=True)
"""+r[r.rindex(' finally:'):]
 p.write_text(r)
if sys.argv[3]=='control':
 # Restore the original dispatcher and high client for this negative control.
 P(f).write_text(original)
 P(h).write_text(first.split('        LD C,16\n        JP ENTERH')[0]+(d/'control.mac').read_text()+'ENTERH:'+first.split('ENTERH:')[1])
 p=P('run.py')
 r=p.read_text()
 r=r[:r.index('  for n in range(2):')]+"""  run('mmsmix')
  run('mmsdrain')
  run('q5check','MMS PASS')
  run('big','PASS 64512')
  print('PASS control',tag,flush=True)
"""+r[r.rindex(' finally:'):]
 p.write_text(r.replace('t.expect(prompt,70)','t.expect(prompt,22)'))
