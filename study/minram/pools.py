"""Specialize only disposable images. Select last n MD0 banks after full claim."""
def specialize(rc,n):
 assert 1<=n<=4
 def transform(name,s):
  def edit(a,b):
   nonlocal s
   assert a in s,(name,a)
   s=s.replace(a,b)
  if not rc:
   if 'META EQU 15' in s:edit('META EQU 15','META EQU '+str(11+n))
   if name=='load':
    edit('CP 16','CP '+str(12+n))
    edit('LD A,15','LD A,'+str(11+n))
    edit('62,15,211','62,%s,211'%(11+n))
   if name=='resident':edit('LOCALP: LD A,B\n        CP 3','LOCALP: LD A,B\n        CP '+str(n-1))
  elif name in ('resident','overlay'):
   edit('ADD A,34','ADD A,'+str(50-2*n))
   if name=='resident':
    edit('CURSOR: DW 66','CURSOR: DW 1')
    edit('LD BC,66 ;','LD BC,1 ;')
    edit('LD BC,2\n        ADD HL,BC\n        PUSH HL\n        CALL BYTES\nMETACT','LD BC,1\n        ADD HL,BC\n        PUSH HL\n        CALL BYTES\nMETACT')
    a=s.index('        LD BC,65\n');b=s.index('        XOR A',a)
    # Preserve service addresses and the load-time bitmap including pinned bits.
    edit(s[a:b], '        LD HL,MBUF\n        SET 0,(HL)\n        DS 23,0\n')
    edit('OR 64\n','OR 0\n')
    edit('SET 6,C','NOP\n        NOP')
    edit('CP 2\n        JP Z,MXALL','CP 1\n        JP Z,MXALL')
    edit('BITPTR: LD A,H\n        CP 8','BITPTR: LD A,H\n        CP '+str(n))
    # Ordinal 0 now starts at least four physical banks above MD0 directory.
    a=s.index('RANGE:  LD A,B');b=s.index('        RET NZ',a)
    edit(s[a:b],f'RANGE:  LD A,B\n        CP {n}\n        JR NC,OUTSIDE\n        DS 9,0\n        CP {n-1}\n')
    edit('LOCALP: LD A,B\n        CP 7','LOCALP: LD A,B\n        CP '+str(n-1))
  if name=='resident':
   edit('DB 2,128,0,0E0H,3,0' if rc else 'DB 1,128,0,0,2,0','DB %d,128,0,%d,%d,0'%(1+rc,n%2*128,n//2))
   edit('LD HL,1984' if rc else 'LD HL,1024','LD HL,'+str(n*256))
  if name=='load':
   if rc:edit('ADD A,66','ADD A,1')
   edit('LD HL,2048' if rc else 'LD HL,1024','LD HL,'+str(n*256))
   edit('LD HL,8048' if rc else 'LD HL,8032','LD HL,'+str(7936+32*(n-1)+(16 if rc else 0)))
   if n<4:edit('        LD HL,IRQT',f'        LD HL,{7936+32*n}\n        LD B,{128-32*n}\nPADBIT: LD (HL),255\n        INC HL\n        DJNZ PADBIT\n        LD HL,IRQT')
  return s
 return transform

def bounded(rc,n=0):
 """When a run reaches the last record, stop before changing bitmap pages."""
 inner=specialize(rc,n) if n else lambda k,s:s
 def transform(name,s):
  s=inner(name,s)
  if name=='resident':
   old='RUNMAP: PUSH BC'
   assert s.count(old)==1
   s=s.replace(old,f'RUNMAP: LD A,D\n        CP {n or (8 if rc else 4)}\n        JR NC,RUNDONE\n        PUSH BC')
  return s
 return transform
