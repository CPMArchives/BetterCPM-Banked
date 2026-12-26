from pathlib import Path as P
import sys,os
n=int(os.environ['PAGES'])
assert n in (1,2)
# All six directory pages shift together. Preserve 1E00h and 1F80h.
db,eb,mb,xb,mask=[(0x1b80,0x1c00,0x1b00,0x1d00,0x1c80),
                  (0x1c80,0x1d00,0x1f00,0x1c00,0x1ee0)][n-1]
def edit(name,pairs):
 p=P(name)
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s)
def word(x):return f'0{x:04X}H'
def byte(x):return f'0{x:02X}H'
d=n*256
edit('dispatch.mac',[
 ('LD H,014H','LD H,'+byte(20+n)),('LD H,017H','LD H,'+byte(23+n)),
 ('CP 016H','CP '+byte(22+n)),('LD H,01BH','LD H,'+byte(eb>>8)),
 ('LD D,01DH','LD D,'+byte(xb>>8)),
 ('LD (EP),A\n        INC D','LD (EP),A\n        LD DE,EBUF'),
 ('OR 080H\n        LD L,A\n        LD H,01CH\n        LD B,(HL)',
  f'OR {byte(mask&255)}\n        LD L,A\n        LD H,{byte(mask>>8)}\n        LD B,(HL)\n        LD H,{byte(mb>>8)}'),
 *[(k+' EQU '+word(old),k+' EQU '+word(new)) for k,old,new in
 [('DCNT',0x1400,0x1400+d),('ECNT',0x1700,0x1700+d),('DBUF',0x1a00,db),
  ('EBUF',0x1b00,eb),('MBUF',0x1c00,mb),('XBUF',0x1d00,xb)]]])
ed=[('01400H',word(0x1400+d)),('01C00H',word(mb)),('01C01H',word(mb+1)),('01C80H',word(mask))]
if sys.argv[1]=='cp':
 edit('cp.mac',[(word(x),word(x+d)) for x in [0x13b8,0x13bf]])
 ed += [('0xfb8',hex(0xfb8+d)),('0x13b8',hex(0x13b8+d)),('013C6H',word(0x13c6+d)),('<=5120','<='+str(5120+d))]
edit('gen.py',ed)
# Move zero-initialized state to the unused tail of the 128-byte STAGE.
# Keep the entry address stable. Only explicitly referenced scalars move.
import re
f=P('dispatch.mac')
s=f.read_text()
off=100
for name,width in [('ACTIVE',1),('RCOUNT',2),('RECENT',2),('LASTPAGE',1),
                   ('CACHED',4),('CLEN',3),('CUNITS',2),('UPPER',1),
                   ('NEXTLEN',2),('PARTLEN',2),('DIRTYD',1),('DIRTYE',1),
                   ('PENDING',1),('OLDX',2),('OLDOS',2)]:
 pattern=rf'^{name}: +(DB|DW) (0(?:,0)*)$'
 match=re.search(pattern,s,re.M)
 assert match and len(match[2].split(','))*(1 if match[1]=='DB' else 2)==width
 s=re.sub(pattern,f'{name} EQU STAGE+{off}',s,flags=re.M)
 off+=width
assert off==127
f.write_text(s)
# Keep the Q9 call-local bytes disjoint from the new permanent scalar area.
if os.environ.get('PRESERVE')=='1':
 assert n==2
 edit('services.mac',[('STAGE:  DS 128','STAGE:  DS 100\nSCALARS: DS 28')])
 s=re.sub(r'EQU STAGE\+(1[0-2][0-9])',lambda m:'EQU SCALARS+'+str(int(m[1])-100),s)
 old='''        OR 0E0H
        LD L,A
        LD H,01EH
        LD B,(HL)'''
 assert old in s
 s=s.replace(old,'''        LD HL,MASKS
        ADD A,L
        LD L,A
        LD B,(HL)''')
 s=s.replace('TEMPLATE:', 'MASKS: DB 1,2,4,8,16,32,64,128\nTEMPLATE:')
 f.write_text(s)
 g=P('gen.py')
 u=g.read_text()
 a=u.index('        LD HL,01EE0H')
 b=u.index('        LD HL,7680',a)
 u=u[:a]+u[b:]
 g.write_text(u.replace(" assert sym['DATA0']==1024"," assert sym['DATA0']==1024 and sym['MASKS']%256<=248 and sym['SCALARS']==sym['STAGE']+100"))
