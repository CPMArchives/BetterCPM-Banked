def begin():
 global t,table
 t=table=''
 owner(1)
def add(s):
 global t
 t+=''.join(('' if ':' in l else '        ')+l+'\n' for l in s.splitlines())
def owner(o):add(f'LD A,{o}\nLD (OWNER),A')
def size(n):add(f'LD HL,{n%65536}\nLD (SIZE),HL\nLD A,{n//65536}\nLD (SIZE+2),A')
def call(op,fail=False):add(f'CALL {op}\nJP {"NC" if fail else "C"},BAD')
def remember():add('LD HL,0AA38H\nLD DE,0AA30H\nLD BC,4\nLDIR')
def new(n,res=False):
 size(n)
 call('RESERVE' if res else 'ALLOC')
 remember()
def report(op,b,mark=None,fail=False):
 global table
 name='B'+str(len(table))
 bound=len(info())+1
 add('CALL POISON')
 if mark:add(f'LD A,{mark}\nOUT (115),A')
 call(op,fail)
 if mark:add(f'LD A,{mark+1}\nOUT (115),A')
 add(f'LD DE,{name}\nCALL VERIFY')
 table+=name+':\n'+db(b+bytes([0xa5])*(bound-len(b)))
def snap(*args,mark=None):report('INFO',info(*args),mark)
def ask(n,r=0,mark=None):report('QUERY',query(n,r),mark)
def done(fn):
 add(f'''JP FINISHED
POISON: LD HL,AVAIL
        LD DE,AVAIL+1
        LD BC,{len(info())}
        LD (HL),165
        LDIR
        RET
VERIFY: LD HL,AVAIL
        LD B,{len(info())+1}
VBYTE:  LD A,(DE)
        CP (HL)
        JP NZ,BAD
        INC DE
        INC HL
        DJNZ VBYTE
        RET''')
 P(fn+'.mac').write_text(t+table+'FINISHED:\n')
begin()
snap(mark=210)
new(129,True)
ask(129,1,212)
snap(1,0,2,2)
owner(2)
report('QUERY',b'',fail=True)
owner(1)
call('READ',True)
call('WRITE',True)
call('FREE')
report('QUERY',b'',fail=True)
snap()
for n in (1,127,128,129,32767,32768,32769,65535,65536,65537,8380159,8380160):
 new(n)
 ask(n)
 call('FREE')
new(1000)
ask(1000,0,214)
ask(1000,0,216)
add('LD A,2\nLD (NEWHO),A')
call('TRANSFER')
report('QUERY',b'',fail=True)
remember()
report('QUERY',b'',fail=True)
owner(2)
ask(1000)
call('FREEALL')
snap()
new(65470*128,True)
ask(65470*128,1)
snap(1,0,65470,2,mark=218)
size(1)
call('ALLOC',True)
call('FREEALL')
snap()
done('bench')
begin()
# Alternate reservations and ordinary allocations. Release an entire owner.
size(129)
add('LD HL,512\nLD (0AC00H),HL\nPAIRS:')
owner(1)
call('RESERVE')
owner(2)
call('ALLOC')
add('LD HL,(0AC00H)\nDEC HL\nLD (0AC00H),HL\nLD A,H\nOR L\nJR NZ,PAIRS')
remember()
snap(1024,1024,1024,114,mark=220)
ask(129,0,222)
add('LD HL,(0AA30H)\nDEC HL\nLD (0AA30H),HL')
owner(1)
ask(129,1,224)
call('FREEALL')
snap(512,1024,0,114)
# First 37 released two-unit holes supply a single multi-extent reservation.
new(73*128-1,True)
ask(73*128-1,1,226)
snap(513,1024,73,114)
call('FREE')
snap(512,1024,0,114)
owner(2)
call('FREEALL')
snap()
# 65,471 units cannot leave room for both new pages.
size(65471*128)
call('RESERVE',True)
snap()
new(65537,True)
owner(1)
new(1000)
snap(2,8,513,2)
call('FREEALL')
snap(1,0,513,2)
owner(2)
call('FREEALL')
snap()
done('edge')
