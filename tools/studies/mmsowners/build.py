from pathlib import Path as P
import sys
v,variant=sys.argv[1:]
root=P(__file__).resolve().parent
assert variant in ('single','page','regression','batch','batreg','control')
batch=variant in ('batch','batreg','control')
page=batch or variant=='page'
p=P('dispatch.mac')
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
# Move one-time mask and directory initialization into the transient installer.
a=s.index('MASKS:')
b=s.index('        LD A,1\n        LD BC,0',a)
s=s[:a]+'BOOT:\n'+s[b:]
dirs=s[s.index('        LD HL,DCNT\n'):s.index('        LD HL,MBUF\n        CALL ZERO')]
edit(dirs,'')
g=P('gen.py').read_text()
g=g.replace('        LD HL,7680',dirs.replace('DCNT','01400H')+'''        LD HL,01C80H
        LD A,1
RMASK:  LD (HL),A
        INC HL
        ADD A,A
        JR NC,RMASK
        LD HL,7680''')
g=g.replace('BOOT PREDICT\'.split','BOOT PREDICT OWNERS\'.split')
# The first bitmap buffer can also be cleared during cold installation.
edit('        LD HL,MBUF\n        CALL ZERO\n','')
g=g.replace('        LD HL,01C80H','''        LD HL,01C00H
        LD DE,01C01H
        LD BC,127
        LD (HL),0
        LDIR
        LD HL,01C80H''')
P('gen.py').write_text(g)
edit('CP 14\n        JR NC,INVALID','CP 15\n        JR NC,INVALID')
edit('FREEALL,BOOT,PREDICT','FREEALL,BOOT,PREDICT,OWNERS')
# Split off extent summation before the length cache is updated.
edit('REMETER: LD L,(IY+5)','REMETER: CALL RUNS\n        JR MSEND\nRUNS:   LD L,(IY+5)')
edit('        JR Z,MSEND','        RET Z')
edit('FREEALL: LD A,1','''OWNERS: XOR A
        LD (OWNER),A
'''+('''        LD A,(VALUE)
        JR STARTPG
''' if page else '')+'''FREEALL: LD A,1
STARTPG:''')
edit('ALLSLOT: LD A,(OWNER)','''ALLSLOT: LD A,(OWNER)
        OR A
        JR Z,SURVEY''')
# owner tags 1..127, reserved bit selects the second half of the client array
edit('ALLNEXT: LD HL,WALK','''SURVEY: LD A,(IY+0)
        OR A
        JR Z,ALLKEEP
        PUSH BC
        CALL RUNS
        LD L,(IY+0)
        LD H,030H
        ADD HL,HL
        ADD HL,HL
        INC (HL)
        JR NZ,INCOK
        INC HL
        INC (HL)
        DEC HL
INCOK:  INC HL
        INC HL
        LD A,(HL)
        ADD A,C
        LD (HL),A
        INC HL
        LD A,(HL)
        ADC A,B
        LD (HL),A
        POP BC
        JR ALLKEEP
ALLNEXT:'''+('''
        LD A,(OWNER)
        OR A
        RET Z''' if page else '')+'''
        LD HL,WALK''')
# Do not fall through into the scan after the last slot.
a=s.index('SURVEY:')
b=s.index('ALLNEXT:',a)
loop=s[a:b]
s=s[:a]+s[b:]
edit('INFO:   LD HL,LIVE',loop+'INFO:   LD HL,LIVE')
# Select the page buffer and counter after flushing, avoiding register saves.
a=s.index('        LD A,L\n        LD E,0\n        LD D,01AH')
b=s.index('NPCLEAR:',a)
s=s[:a]+'''        LD A,H
        CP 016H
        LD A,L
        PUSH AF
        JR NZ,NEWE
        CALL FLUSHD
        JR NPBACK
NEWE:   CALL FLUSHE
NPBACK: POP AF
        LD DE,DBUF
        LD BC,DNUM
        LD (DP),A
        JR Z,NPCLEAR
        LD (EP),A
        INC D
        INC BC
'''.replace('        LD (DP),A\n        JR Z,NPCLEAR','        JR NZ,NPED\n        LD (DP),A\n        JR NPCLEAR\nNPED:')+s[b:]
# Page selection on the paged path is 1..255.
p.write_text(s)
# Keep the measurement cache intact. Propagate read carry to the scanner.
a,b=s.index('RUNS:   LD L'),s.index('MSEND:')
run=s[a:b].replace('        CALL GETEXT\n        LD A,','        CALL GETEXT\n        RET C\n        LD A,').replace('        POP HL\n        LD E,','        POP HL\n        RET C\n        LD E,')
s=s[:a]+s[b:]
edit('        JR MSEND\nMSEND:', 'MSEND:')
edit('TRANSFER: CALL NORMAL',run+'TRANSFER: CALL NORMAL')
edit('        CALL RUNS\n        LD L,(IY+0)','        CALL RUNS\n        JR C,ABANDON\n        LD L,(IY+0)')
edit('INFO:   LD HL,LIVE','ABANDON: POP BC\n        RET\nINFO:   LD HL,LIVE')
edit('        LD A,L\n        CALL DLOAD\n        LD IY,DBUF\n        LD B,18\nALLSLOT:', '        LD A,L\n        CALL DLOAD\n        RET C\n        LD IY,DBUF\n        LD B,18\nALLSLOT:')
# save the directory pointer around a possible dirty eviction
for c in 'DE':
 edit(f'        PUSH AF\n        CALL FLUSH{c}\n        POP AF\n        LD HL,{c}P',f'        PUSH HL\n        PUSH AF\n        CALL FLUSH{c}\n        POP AF\n        POP HL')
p.write_text(s)
if variant not in ('regression','batreg'):
 base=(root.parent/'mmsreport/build.py').read_text()
 w=4
 exec(base[base.index('def number'):base.index("p=P('start.mac')")])
 exec((root.parent/'mmsreport/guest.py').read_text().split('\nbegin()')[0])
 exec((root/'guest.py').read_text())
 if variant=='control':exec((root/'control.py').read_text())
if batch:
 # First batch starts at 1. Later calls start on multiples of 16.
 s=s.replace('        LD A,(VALUE)\n        JR STARTPG','        JR ALLPG')
 edit('STARTPG:\n        LD (WALK),A\nALLPG:  LD A,(WALK)','STARTPG:\n        LD (VALUE),A\nALLPG:  LD A,(VALUE)')
 a=s.index('ALLNEXT:')
 b=s.index('        CALL FLUSHD',a)
 s=s[:a]+'''ALLNEXT: LD HL,VALUE
        INC (HL)
        JR Z,ALLDONE
        LD A,(OWNER)
        OR A
        JR NZ,ALLPG
        LD A,(HL)
        AND 15
        JR NZ,ALLPG
        RET
ALLDONE:
'''+s[b:]
 p.write_text(s)
 for f in ('bench.mac','edge.mac'):
  target=P(f)
  u=target.read_text().replace('LD A,(VALUE)\n                INC A\n                JR NZ,PGLOOP','LD A,(VALUE)\n        AND 240\n        ADD A,16\n        JR NZ,PGLOOP')
  if variant in ('batch','control'):assert 'ADD A,16' in u and u!=target.read_text()
  target.write_text(u)
