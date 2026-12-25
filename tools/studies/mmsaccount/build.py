from pathlib import Path as P
import sys,re
v,variant=sys.argv[1:]
assert variant in ('count','hybrid','scan','audit')
s=P('dispatch.mac').read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
full=variant=='scan'
dirs=variant in ('hybrid','scan')
if dirs:
 for k in ('LIVE','EXTS'):
  for op in ('INC','DEC'):
   edit(f'        LD HL,({k})\n        {op} HL\n        LD ({k}),HL\n','')
 edit('NPCLEAR: PUSH AF\n        LD A,(BC)\n        INC A\n        LD (BC),A','NPCLEAR: PUSH AF')
 edit('EMPTY:  LD A,(DE)\n        DEC A\n        LD (DE),A','EMPTY:')
 for x in ('LD BC,DNUM','LD DE,DNUM','LD DE,ENUM'):edit('        '+x+'\n','')
 edit('        INC D\n        INC BC\nNPCLEAR','        INC D\nNPCLEAR')
if full:
 # No free count, including for admission. End a failed search after one turn.
 edit(s[s.index('TAKEU:'):s.index('PROBE:')],'TAKEU:  LD HL,(CURSOR)\n')
 edit('        JR PROBE','''        LD DE,(CURSOR)
        LD A,H
        CP D
        JR NZ,PROBE
        LD A,L
        CP E
        JR NZ,PROBE
        JP ERROR''')
 edit('        LD HL,(FREEU)\n        INC HL\n        LD (FREEU),HL\n','')
 edit('UPDATEFREE: LD HL,(FREEU)\n        ADD HL,BC\n        LD (FREEU),HL','UPDATEFREE:')
 edit('        EX DE,HL\n        LD HL,(FREEU)\n        SBC HL,DE\n        RET C\n        CALL NEWD','        CALL NEWD')
 edit('        DEC HL\n        EX DE,HL\n        LD HL,(FREEU)\n        OR A\n        SBC HL,DE\n        LD (FREEU),HL\n','')
 assert '(FREEU)' not in s
# Temporary comparison snapshot in audit only. Scan reads the current bitmap
# buffer directly and all other records through the existing I/O buffer.
info='INFO:   NOP\n'
if variant=='audit':
 info+='''        LD HL,FREEU
        LD DE,SAVED
        LD BC,8
        LDIR
'''
if full or variant=='audit':
 info+='''        LD HL,0
        LD C,63
BITPAGE: PUSH BC
        LD A,(MP)
        CP C
        LD DE,MBUF
        JR Z,COUNTMAP
        PUSH HL
        LD B,0
        LD DE,XBUF
        CALL RREC
        POP HL
        JR C,READERR
        LD DE,XBUF
COUNTMAP: LD B,128
MAPBYTE: LD A,(DE)
        CPL
        OR A
        JR Z,NEXTBYTE
        CP 255
        JR NZ,ONES
        LD A,L
        ADD A,8
        LD L,A
        JR NC,NEXTBYTE
        INC H
        JR NEXTBYTE
ONES:   LD C,A
        DEC A
        AND C
        INC HL
        JR NZ,ONES
NEXTBYTE: INC DE
        DJNZ MAPBYTE
        POP BC
        DEC C
        JP P,BITPAGE
        LD (FREEU),HL
        JR METERS
READERR: POP BC
        SCF
        RET
'''
if dirs or variant=='audit':
 info+='''METERS: LD HL,DCNT+1
        CALL DIRSUM
        LD (DNUM),A
        LD (LIVE),DE
        LD HL,ECNT+1
        CALL DIRSUM
        LD (ENUM),A
        LD (EXTS),DE
'''
if variant=='audit':
 info+='''        LD HL,FREEU
        LD DE,SAVED
        LD B,8
COMPARE: LD A,(DE)
        CP (HL)
        JP NZ,ERROR
        INC HL
        INC DE
        DJNZ COMPARE
'''
info+='''        LD HL,FREEU
        LD DE,0AA12H
        LD BC,8
        LDIR
        LD A,(DNUM)
        LD L,A
        LD H,0
        LD A,(ENUM)
        LD E,A
        LD D,0
        ADD HL,DE
        LD DE,64
        ADD HL,DE
        LD (0AA1AH),HL
        LD DE,(FREEU)
        ADD HL,DE
        EX DE,HL
        LD HL,0
        OR A
        SBC HL,DE
        LD (0AA1CH),HL
        OR A
        RET
'''
if dirs or variant=='audit':
 info+='''DIRSUM: LD DE,0
        LD BC,0
DSLOT:  LD A,(HL)
        OR A
        JR Z,DNEXT
        INC B
        ADD A,E
        LD E,A
        JR NC,DNEXT
        INC D
DNEXT:  INC L
        JR NZ,DSLOT
        LD A,B
        RET
'''
if variant=='audit':info+='SAVED: DW 0,0,0,0\n'
edit(s[s.index('INFO:'):s.index('; Probe one byte')],info)
P('dispatch.mac').write_text(s)
# Add explicit accounting checks to all inherited snapshot assertions.
for file in ('start','bench','edge'):
 p=P(file+'.mac')
 t=p.read_text()
 def check(m):
  free,packed=map(int,m.group(2,3))
  meta=64+packed%256+packed//256
  a=m.group(1)
  if file=='bench' and free==60750:
   a='        LD A,220\n        OUT (115),A\n'+a.replace('        JP C,BAD\n','        JP C,BAD\n        LD A,221\n        OUT (115),A\n',1)
  return a+''.join(f'        LD HL,(AVAIL+{k})\n        LD DE,{val}\n        OR A\n        SBC HL,DE\n        JP NZ,BAD\n' for k,val in [(8,meta),(10,65536-meta-free)])
 pattern=r'(        CALL INFO\n        JP C,BAD\n        LD HL,\(AVAIL\+0\)\n        LD DE,(\d+)\n        OR A\n        SBC HL,DE\n        JP NZ,BAD\n        LD HL,\(AVAIL\+2\)\n        LD DE,(\d+)\n        OR A\n        SBC HL,DE\n        JP NZ,BAD\n)'
 t,n=re.subn(pattern,check,t)
 print(file,n,t.count('CALL INFO'))
 if file=='edge':
  t=t.replace('        CALL FREE\n        JP C,BAD\n        CALL QUERY','        LD A,222\n        OUT (115),A\n        CALL FREE\n        JP C,BAD\n        LD A,223\n        OUT (115),A\n        CALL QUERY')
 p.write_text(t)
 assert n=={'start':1,'bench':2,'edge':19}[file]
# Separate early refusal from the inherited late refusal due to page overhead.
p=P('edge.mac')
t=p.read_text()
key='        LD HL,57216\n'
assert t.count(key)==1
t=t.replace(key,'''        LD HL,57472
        LD (SIZE),HL
        LD A,127
        LD (SIZE+2),A
        LD A,224
        OUT (115),A
        CALL ALLOC
        JP NC,BAD
        LD A,225
        OUT (115),A
        CALL INFO
        JP C,BAD
        LD HL,(AVAIL+0)
        LD DE,65472
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(AVAIL+2)
        LD DE,0
        OR A
        SBC HL,DE
        JP NZ,BAD
'''+key)
for marker,free in [(226,65472),(228,0)]:
 key=f'        CALL INFO\n        JP C,BAD\n        LD HL,(AVAIL+0)\n        LD DE,{free}\n'
 i=t.index(key,t.index('        LD HL,57216'))
 t=t[:i]+f'        LD A,{marker}\n        OUT (115),A\n'+t[i:].replace('        JP C,BAD\n',f'        JP C,BAD\n        LD A,{marker+1}\n        OUT (115),A\n',1)
p.write_text(t)
