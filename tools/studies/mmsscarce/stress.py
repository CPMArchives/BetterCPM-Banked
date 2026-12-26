# Same quick service with a separate client and serial fixture.
a=src.index('setup()\nprobe(')
b=src.index('# Shift the initial')
src=src[:a]+"""setup()
base=0
alloc(3000)
alloc(1,units=40)
alloc(1588)
alloc(1,units=60329)
drop(2999)
probe('one unit before five-unit tail',6,5)
drop(3001)
probe('40-unit interior and five-unit tail',46,45)
# Exact two-slot allocation still leaves the lowest hole. No third slot.
owner(3)
size(44*128+1)
add('CALL ALLOC\\nJP C,BAD\\nCALL DATA')
serial+=1
probe('no extent slots left',1,0)
clear(3)
probe('after cleanup',46,45)
clear(1)
finish('bench')
before=serial
setup()
serial=before
base2=serial
# Create 36 holes by releasing the odd objects in a 72-unit sequence.
alloc(36,pairs=True)
alloc(4517,2)
clear(1)
# 4553 occupied extents, 37 slots remaining. The first 21 runs must
# be processed normally. The remaining plan uses 15 holes and the tail.
probe('37 slots, 36 holes plus tail',60409,60409)
# After 21 single-unit runs the planner switches to the tail for 15 units.
# 4575 occupied slots. A further request can use the tail and 14 of 15 holes.
alloc(1,1,36)
probe('15 slots after partial allocation',60373,60372)
clear(1)
clear(2)
probe('G32 exhausted',65472,0)
finish('edge')
"""+src[b:]
src=src.replace('for old in [base+3001+2*j for j in range(17)]+[base+3002]:','for old in [2999,3001]:').replace('if i in (234,236,238,240,242,244):','if i in (210,212,216,218,220):')
