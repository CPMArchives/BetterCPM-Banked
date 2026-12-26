from pathlib import Path
import sys
v,opt=sys.argv[1:]
assert opt in ('B','E','bare')
def edit(file,a,b):
 p=Path(file)
 s=p.read_text()
 assert a in s,a
 p.write_text(s.replace(a,b))
g='gen.py'
d='dispatch.mac'
s='services.mac'
if opt!='bare':
 # Use the top owner bit for RESERVE. Export the old private QUERY format.
 edit(s,'LD A,(IX+1)\n        OR A','BIT 7,(IX+0)')
 edit(s,'LD (IX+1),0\n        OR A\n        RET','LD A,(LASTID)\n        JP STAMP')
 edit(s,'ALL:    LD A,(OWNER)\n        CP (IX+0)','ALL:    LD A,(IX+0)\n        AND 127\n        LD HL,OWNER\n        CP (HL)')
 edit(s,'LOCATE: OR A','LOCATE: LD (LASTID),A\n        OR A')
 edit(s,'LD A,(OWNER)\n        OR A\n        JP Z,ERROR\n        CP (IX+0)','LD A,(IX+0)\n        AND 127\n        JP Z,ERROR\n        LD HL,OWNER\n        CP (HL)')
 edit(d,'LD A,(HELD)\n        LD (IX+1),A\n        LD A,(OWNER)','LD A,(HELD)\n        RRCA\n        LD HL,OWNER\n        OR (HL)')
 edit(d,'SUB B\n        INC A\n        OR A\n        RET','SUB B\n        INC A\n        JP STAMP')
 edit(d,'LD (DE),A\n        POP IX\n        RET','LD (DE),A\n        POP IX\n        RLC (IX+0)\n        RRA\n        RLCA\n        LD (IX+1),A\n        SRL (IX+0)\n        OR A\n        RET')
 edit(d,'POP BC\n        LD A,C','POP BC\n        CALL CHECKGEN\n        JR C,INVALID\n        LD A,C')
 guard=Path('../guard.mac').read_text()
 if opt=='B':
  guard=guard.replace('; @next@','LD E,A\n        LD D,0\n        LD HL,HISTORY-1\n        ADD HL,DE').replace('HISTORY: DB 0','HISTORY: DS 255')
 else:guard=guard.replace('; @next@','LD HL,HISTORY')
 edit(d,'TEMPLATE:',guard+'TEMPLATE:')
 # DS within the assembled service image is initialized and included in its size.
 edit(g," assert sym['DISPATCH']", " print('history',hex(sym['HISTORY']),flush=True)\n assert sym['DISPATCH']")
 edit(g,"COMMON: LD B,A","COMMON: "+Path('../wrapper.mac').read_text())
 edit(g,"        CALL {gate}\n        LD A,B",'''        CALL {gate}
        LD A,B
        RET C
        LD A,(0AA21H)
        OR A
        LD L,A
        LD H,0ACH
        LD A,(0AA20H)
        JR Z,NOISSUE
        LD (HL),A
NOISSUE: LD A,B''')
 # Q5CHECK reconstructs the expected test handles after BIG occupies the TPA.
 boot='''        LD HL,0AC01H
        LD B,255
        LD A,2
RESTAGS: LD (HL),A
        INC HL
        DJNZ RESTAGS
        LD A,4
        LD (0AC01H),A
        LD (0AC02H),A
        LD (0AC03H),A
''' if opt=='B' else '''        LD HL,0AC01H
        LD B,255
        LD A,6
RESTAGS: LD (HL),A
        INC A
        INC HL
        DJNZ RESTAGS
'''
 p=Path('checkclient.mac')
 p.write_text(boot+p.read_text())
 # High MAP client uses slot 1 directly in the two-hole case.
 h=Path('../high.mac').read_text()
 for target in ['        LD HL,0FF00H','        LD C,12\n        CALL ENTRY\n        JP NC,FAIL1\n        LD HL,128']:
  assert target in h
  h=h.replace(target,'        LD A,(0AA20H)\n        LD (0AA1EH),A\n'+target)
 Path('taghigh.mac').write_text(h)
 edit(g,"Path('../high.mac')","Path('taghigh.mac')")
 # Rebase helper to the current end of the linked dispatcher and overlay.
 if v!='rc':
  orig=0xe20 if v=='cp' else 0xe06
  file='cp.mac' if v=='cp' else 'services.mac'
  edit(g," assert not rc and len(data)", " print('offset',hex(len(data)),flush=True)\n assert not rc and len(data)")
  delta={'B':364,'E':106}[opt]
  for n in [orig,orig-2048]:edit(g,hex(n),hex(n+delta))
  edit(file,f'0{orig:X}H',f'0{orig+delta:X}H')
if opt=='B':
 edit(g," assert sym['DISPATCH']", """ pos=sym['HISTORY']-2048
 data=data[:pos]+bytes(255)+data[pos+255:]
 assert sym['DISPATCH']""")
