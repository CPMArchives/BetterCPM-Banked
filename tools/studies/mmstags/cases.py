"""Generate private guest checks, with identical timed calls in the bare control."""
from pathlib import Path
import sys
opt=sys.argv[1]
out=[]
def emit(*a):out.extend('        '+s for s in a)
def label(s):out.append(s+':')
def mark(n):
 if sys.argv[2]=="dma" and 220<=n<=224:n+=20
 emit('LD A,'+str(n),'OUT (115),A')
def stage(n):emit('LD A,'+str(ord(n)),'LD (FAILED+8),A')
def put(a,n):emit('LD A,'+str(n),'LD ('+a+'),A')
def word(a,n):emit('LD HL,'+str(n),'LD ('+a+'),HL')
def cp(a,b):emit('LD A,('+a+')','LD ('+b+'),A')
def call(op,i=None,fail=False):
 if i!=None:emit('LD A,'+str(i))
 emit('CALL '+op,'JP '+('NC' if fail else 'C')+',BAD')
def repeat(name,times,fn):
 put('0AD00H',times%256)
 label(name)
 fn()
 emit('LD HL,0AD00H','DEC (HL)','JP NZ,'+name)
tag='0AC01H'
old='0AD01H'
cur='0AD02H'
stage('M')
put('OWNER',19)
put('OBJECT',1)
put('DEST',2)
put('NEWHO',20)
put('SIZE+2',0)
word('SIZE',128)
word('LENGTH',1)
word('OFFSET',0)
put('OFFSET+2',0)
word('TOFF',0)
put('TOFF+2',0)
word('BUF','0B000H')
put('VALUE',75)
mark(210)
call('ALLOC')
mark(211)
call('QUERY',1)
mark(212)
call('FILL')
mark(213)
call('READ')
mark(214)
call('TRANSFER',1)
mark(215)
put('OWNER',20)
mark(216)
call('FREE',1)
mark(217)
def pair():
 call('ALLOC')
 call('FREE',1)
repeat('TIMED',64,pair)
mark(218)
if opt!='bare':
 stage('N')
 call('ALLOC')
 cp(tag,old)
 call('RESIZE',1)
 call('QUERY',1)
 call('FREE',1)
 call('ALLOC')
 cp(tag,cur)
 call('ALLOC')
 cp(old,tag)
 mark(220)
 call('QUERY',1,True)
 mark(221)
 for op in ['FREE','TRANSFER','RESIZE']:call(op,1,True)
 for op in ['FILL','WRITE','READ','COPY']:call(op,fail=True)
 put('OBJECT',2)
 put('DEST',1)
 call('COPY',fail=True)
 put('OBJECT',1)
 put('DEST',2)
 cp(cur,tag)
 call('COPY')
 call('QUERY',1)
 # Send away and back. The previous tag must no longer authorize access.
 cp(tag,old)
 put('NEWHO',21)
 call('TRANSFER',1)
 call('QUERY',1,True)
 put('OWNER',21)
 put('NEWHO',20)
 call('TRANSFER',1)
 put('OWNER',20)
 cp(tag,cur)
 cp(old,tag)
 call('QUERY',1,True)
 cp(cur,tag)
 call('QUERY',1)
 call('FREEALL')
 stage('O')
 # Recycle the owner number, then test all 256 distances on a hot slot.
 call('ALLOC')
 cp(tag,old)
 call('FREEALL')
 put('OWNER',21)
 call('FREEALL')
 put('OWNER',20)
 def hot():
  call('ALLOC')
  cp(tag,cur)
  cp(old,tag)
  call('QUERY',1,True)
  cp(cur,tag)
  call('FREE',1)
 repeat('HOT',255,hot)
 call('ALLOC')
 cp(old,tag)
 call('QUERY',1)
 call('FILL')
 call('READ')
 emit('LD A,(0B000H)','CP 75','JP NZ,BAD')
 mark(222)
 call('FREE',1)
 stage('P')
 # Keep 1 live. Issue 255 objects in 2, then replace 1 exactly once.
 call('ALLOC')
 cp(tag,old)
 def other():
  call('ALLOC')
  call('FREE',2)
 repeat('OTHERID',255,other)
 call('FREE',1)
 call('ALLOC')
 cp(tag,cur)
 put('VALUE',33)
 call('FILL')
 cp(old,tag)
 put('VALUE',77)
 call('FILL',fail=opt=='B')
 cp(cur,tag)
 call('READ')
 emit('LD A,(0B000H)','CP '+('33' if opt=='B' else '77'),'JP NZ,BAD')
 mark(223 if opt=='B' else 224)
 call('FREEALL')
call('INFO')
emit('CP 32','JP NZ,BAD','LD A,(AVAIL+2)','CP 1','JP NZ,BAD')
p=Path('checkclient.mac')
t=p.read_text()
if opt!='bare':
 pos=t.index('        LD A,255\n        CALL FREE')
 t=t[:pos]+'        LD A,(0ACFFH)\n        LD (0AD03H),A\n'+t[pos:]
 pos=t.index('        CALL READ\n        JP NC,BAD',pos)
 t=t[:pos]+'''        LD A,(0ACFFH)
        LD (0AD04H),A
        LD A,(0AD03H)
        LD (0ACFFH),A
        LD A,255
        CALL QUERY
        JP NC,BAD
        LD A,(0AD04H)
        LD (0ACFFH),A
        LD A,255
        CALL QUERY
        JP C,BAD
'''+t[pos:]
 p2=Path('taghigh.mac')
 h=p2.read_text().replace('        LD A,232','''        LD HL,0AA1EH
        INC (HL)
        LD C,12
        CALL ENTRY
        JP NC,FAIL1
        LD HL,0AA1EH
        DEC (HL)
        LD A,232''')
 p2.write_text(h)
p.write_text(t+'\n'.join(out)+'\n')
