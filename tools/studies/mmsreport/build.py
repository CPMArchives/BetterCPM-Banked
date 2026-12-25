from pathlib import Path as P
import sys,re
v,variant=sys.argv[1:]
root=P(__file__).resolve().parent
assert variant in ('wide','packed','raw','regress','tight','proof','lean','repeat')
wide=variant!='packed'
w=4 if wide else 3
p=P('dispatch.mac')
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
def section(a,b,c):
 edit(s[s.index(a):s.index(b,s.index(a))],c)
# The high owner bit on a live seven-byte descriptor is provisional.
edit('QUERY,ERROR,ERROR,TRANSFER','QUERY,ERROR,RESERVE,TRANSFER')
edit('ALLOC:  CALL READY','''RESERVE: CALL ALLOC
        RET C
        SET 7,(IY+0)
        LD HL,(RCOUNT)
        LD DE,(RREQUEST)
        ADD HL,DE
        LD (RCOUNT),HL
        OR A
        RET
RCOUNT: DW 0
RREQUEST: DW 0
ALLOC:  CALL READY''')
edit('        LD (NEED),HL\n        EX DE,HL','        LD (NEED),HL\n        LD (RREQUEST),HL\n        EX DE,HL')
edit('        LD B,(IX+4)\n        LD A,B','''        LD B,(IX+4)
        BIT 7,(IY+0)
        JR Z,UNHELD
        LD HL,(RCOUNT)
        OR A
        SBC HL,BC
        LD (RCOUNT),HL
UNHELD: LD A,B''')
edit('ALLSLOT: LD A,(OWNER)\n        CP (IY+0)','ALLSLOT: LD A,(OWNER)\n        XOR (IY+0)\n        AND 127')
for a in ['TRANSFER: CALL LOOK','ACCESS: LD (MODE),A\n        CALL LOOK']:
 edit(a,a.replace('CALL LOOK','CALL NORMAL'))
edit('FREE:   CALL LOOK','''NORMAL: CALL LOOK
        RET C
        LD A,(IY+0)
        RLCA
        RET
FREE:   CALL LOOK''')
# Deduplicate the two full-serial tests. Preserve B as outer slot count.
section('        LD IY,(RECENT)','SCANALL:', '''        LD IY,(RECENT)
        CALL MATCH
        RET Z
''')
section('LSLOT:','        LD (RECENT),IY','''LSLOT:  CALL MATCH
        JR NZ,LMISS
''')
edit('NORMAL: CALL LOOK','''MATCH:  LD A,(OWNER)
        XOR (IY+0)
        AND 127
        RET NZ
        PUSH IY
        POP DE
        LD HL,0AA30H
        LD C,4
MATCHB: INC DE
        LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        DEC C
        JR NZ,MATCHB
        RET
NORMAL: CALL LOOK''')
section('QUERY:', '; Units in BC',f'''QUERY:  CALL LOOK
        RET C
        CALL MEASURE
        LD (0AA12H),HL
        LD (0AA14H),A
'''+('        XOR A\n        LD (0AA15H),A\n' if wide else '')+f'''        LD A,(IY+0)
        AND 128
        RLCA
        LD (0{0xaa12+2*w:X}H),A
        LD H,B
        LD L,C
        LD DE,0{0xaa12+w:X}H
        JP BYTES
''')
# INFO. Live count, interface revision, capabilities, backend, unit bytes, capacity,
# then free, metadata, reserved, ordinary rounded payload. All counts little endian.
edit('LIVE: DW 0','''LIVE: DW 0
        DB 1,255,3,'''+('1' if v=='cp' else '2')+''',128,0,0,128'''+(',0' if wide else ''))
section('INFO:', '; Probe one byte',f'''INFO:   LD HL,LIVE
        LD DE,0AA12H
        LD BC,{7+w}
        LDIR
        LD HL,(FREEU)
        CALL BYTES
        LD HL,(DNUM)
        LD A,H
        LD H,0
        ADD A,L
        LD L,A
        RL H
        LD BC,64
        ADD HL,BC
        PUSH HL
        CALL BYTES
        LD HL,(RCOUNT)
        CALL BYTES
        POP BC
        LD HL,(RCOUNT)
        ADD HL,BC
        LD BC,(FREEU)
        ADD HL,BC
        LD B,H
        LD C,L
        LD HL,0
        OR A
        SBC HL,BC
        JP BYTES
''')
section('MXOUT:', '; Consume one', '''MXOUT:  LD DE,0AA12H
BYTES:  XOR A
        LD A,H
        RRA
        LD H,A
        LD A,L
        RRA
        LD L,A
        LD A,0
        RRA
        LD (DE),A
        INC DE
        LD A,L
        LD (DE),A
        INC DE
        LD A,H
        LD (DE),A
        INC DE
        XOR A
'''+('        LD (DE),A\n        INC DE\n' if wide else '')+'''        RET
''')
# Record this size before reclaiming unused state within the existing DATA0 block.
if variant in ('wide','packed','regress'):
 # Last 48 bytes are initially zero in this lab. Keep them distinct from
 # the planner's first 80 bytes, and never alias caller inputs.
 cursor=80
 for name,n in [('RCOUNT',2),('RREQUEST',2),('CACHED',4),('CLEN',3),('CUNITS',2),('TAIL',1),('RECENT',2),('LASTPAGE',1),('DP',1),('EP',1),('WALK',1),('SEEK',1),('NEED',2),('FIRSTU',2),('NUNIT',2),('TEMP',2),('DIRTYD',1),('DIRTYE',1),('MXCAP',2),('MXPG',1),('MXEP',1),('MXLEFT',1),('MXRUN',1),('MXSKIP',1),('DNUM',1),('ENUM',1),('EXTS',2),('FREEU',2)]:
  if name=='FREEU':continue
  m=re.search('^'+name+r': +D[BW] [0,]+$',s,re.M)
  assert m,name
  edit(chr(10)+m[0],chr(10)+name+' EQU STAGE+'+str(cursor))
  cursor+=n
 print('STAGE end',cursor,flush=True)
 assert cursor<=128
 edit('AFTER: DW 0\n','')
 edit('BATCH:  DB 0\n','')
 s=s.replace('        LD (BATCH),A\n','')
if variant in ('tight','proof','lean','repeat'):exec((root/'tight.py').read_text())
if variant in ('lean','repeat'):
 # Call-local state only. No live counter or cache survives here.
 cursor=80
 for name,n in [('RREQUEST',2),('TAIL',1),('WALK',1),('SEEK',1),('NEED',2),('FIRSTU',2),('NUNIT',2),('TEMP',2),('MXCAP',2),('MXPG',1),('MXEP',1),('MXLEFT',1),('MXRUN',1),('MXSKIP',1)]:
  m=re.search('^'+name+r': +D[BW] [0,]+$',s,re.M)
  assert m,name
  edit(chr(10)+m[0],chr(10)+name+' EQU STAGE+'+str(cursor))
  cursor+=n
 assert cursor==100
p.write_text(s)
def number(n,b=w):
 return n.to_bytes(b,'little')
def info(live=0,payload=0,res=0,pages=0):
 return number(live,2)+bytes([1,255,3,1 if v=='cp' else 2,128])+b''.join(number(i*128) for i in (65536,65472-pages-payload-res,64+pages,res,payload))
def query(n,r):
 return number(n)+number((n+127)//128*128)+bytes([r])
def db(b):
 return '        DB '+','.join(map(str,b))+'\n'
p=P('start.mac')
p.write_text(p.read_text().split('        CALL INFO')[0]+'''        CALL INFO
        JP C,BAD
        LD DE,EXPECT
        LD HL,AVAIL
        LD B,'''+str(len(info()))+'''
CHECK0: LD A,(DE)
        CP (HL)
        JP NZ,BAD
        INC HL
        INC DE
        DJNZ CHECK0
        JP READY0
EXPECT:
'''+db(info())+'READY0:\n')
if variant in ('regress','proof','repeat'):
 for fn in ['edge','bench']:
  p=P(fn+'.mac')
  t=p.read_text()
  def adapt(m):
   n=int(m[1])*128
   return f"""        LD HL,(AVAIL+11)
        LD DE,{n%65536}
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(AVAIL+13)
        LD DE,{n//65536}
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,AVAIL"""
  t=re.sub(r'        LD HL,\(AVAIL\)\n        LD DE,(\d+)\n        OR A\n        SBC HL,DE\n        JP NZ,BAD\n        LD HL,AVAIL',adapt,t)
  p.write_text(t.replace('LD BC,12\n','LD BC,27\n').replace('LD B,12\n','LD B,27\n').replace('(0AA1BH)','(AVAIL)').replace('(0AA1DH)','(AVAIL+2)'))
else:
 exec((root/'guest.py').read_text())
if variant in ('regress','proof','repeat'):
 # At the directory ceiling the 255 + 255 page sum carries out of a byte.
 p=P('edge.mac')
 t=p.read_text()
 tag='        LD A,232\n        OUT (115),A'
 assert t.count(tag)==1
 t=t.replace(tag,'''        LD HL,AVAIL
        LD DE,CEILING
        LD B,27
CKFULL: LD A,(DE)
        CP (HL)
        JP NZ,BAD
        INC DE
        INC HL
        DJNZ CKFULL
        JR PASTFULL
CEILING:
'''+db(info(4590,4590,0,510))+'PASTFULL:\n'+tag)
 p.write_text(t)
