# Mutate owner after the descriptor has already been read. The report must
# demonstrate staleness even though both global snapshots agree.
begin()
new(129)
snap(1,2,0,2)
add('''LD HL,0C000H
LD DE,0C001H
LD BC,1023
LD (HL),0
LDIR
LD A,1
LD (VALUE),A''')
call('OWNERS')
add('LD A,2\nLD (NEWHO),A')
call('TRANSFER')
remember()
owner(2)
ask(129)
add('''LD A,16
REST: LD (VALUE),A
CALL OWNERS
JP C,BAD
LD A,(VALUE)
ADD A,16
JR NZ,REST''')
snap(1,2,0,2)
add('''LD HL,0C004H
LD DE,1
LD BC,2
CALL ROW
CALL EMPTY
LD A,238
OUT (115),A''')
check(240,2,(2,1,2))
call('FREEALL')
finish('bench')
begin()
add('LD A,127\nEACH: LD (OWNER),A')
size(128)
call('ALLOC')
size(129)
call('RESERVE')
add('LD A,(OWNER)\nDEC A\nJR NZ,EACH')
snap(254,127,254,30)
add('''CALL REPORT
LD A,127
ALLID: LD (OWNER),A
LD H,48
LD L,A
ADD HL,HL
ADD HL,HL
PUSH HL
LD DE,1
LD BC,1
CALL ROW
POP HL
INC H
INC H
LD DE,1
LD BC,2
CALL ROW
LD A,(OWNER)
DEC A
JR NZ,ALLID
CALL EMPTY
LD A,242
OUT (115),A''')
snap(254,127,254,30)
finish('edge')
