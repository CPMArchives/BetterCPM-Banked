# Expected owner rows expressed as (tag,object count,rounded units).
def check(marker,pages,*rows):
 assert len({a for a,b,c in rows})==len(rows)
 args=(sum(b for a,b,c in rows),sum(c for a,b,c in rows if a<128),sum(c for a,b,c in rows if a>128),pages)
 snap(*args)
 add(f'''LD A,{marker}
LD (FAILED+8),A
OUT (115),A
CALL REPORT
LD A,{marker+1}
OUT (115),A''')
 for a,b,c in rows:
  add(f'LD HL,{49152+a*4}\nLD DE,{b}\nLD BC,{c}\nCALL ROW')
 add('CALL EMPTY')
 snap(*args)
def finish(fn):
 add('JP SKIP')
 add((root/'client.mac').read_text().replace('; @scan@','''LD A,1
PGLOOP: LD (VALUE),A
        LD A,206
        OUT (115),A
        CALL OWNERS
        JP C,BAD
        LD A,207
        OUT (115),A
        LD A,(VALUE)
        INC A
        JR NZ,PGLOOP''' if page else '''CALL OWNERS
        JP C,BAD'''))
 add('SKIP:')
 done(fn)
begin()
check(210,0)
new(1000)
new(129,True)
owner(127)
new(1,True)
owner(2)
new(65537)
ask(65537)
check(212,2,(1,1,8),(129,1,2),(255,1,1),(2,1,513))
ask(65537)
add('LD A,1\nLD (NEWHO),A')
call('TRANSFER')
report('QUERY',b'',fail=True)
remember()
owner(1)
check(214,2,(1,2,521),(129,1,2),(255,1,1))
ask(65537)
call('FREE')
check(216,2,(1,1,8),(129,1,2),(255,1,1))
call('FREEALL')
check(218,2,(255,1,1))
owner(127)
call('FREEALL')
new(65470*128,True)
check(220,2,(255,1,65470))
call('FREEALL')
check(222,0)
finish('bench')
begin()
add('LD HL,512\nLD (0AC00H),HL\nPAIRS:')
owner(1)
size(129)
call('RESERVE')
owner(2)
size(128)
call('ALLOC')
add('LD HL,(0AC00H)\nDEC HL\nLD (0AC00H),HL\nLD A,H\nOR L\nJR NZ,PAIRS')
check(224,114,(129,512,1024),(2,512,512))
owner(127)
add('LD HL,3566\nLD (0AC00H),HL\nFILLUP:')
call('ALLOC')
add('LD HL,(0AC00H)\nDEC HL\nLD (0AC00H),HL\nLD A,H\nOR L\nJR NZ,FILLUP')
check(226,510,(129,512,1024),(2,512,512),(127,3566,3566))
call('ALLOC',True)
owner(1)
call('FREEALL')
check(228,510,(2,512,512),(127,3566,3566))
new(73*128-1,True)
ask(73*128-1,1)
check(230,510,(129,1,73),(2,512,512),(127,3566,3566))
ask(73*128-1,1)
call('FREE')
owner(127)
call('FREEALL')
check(232,114,(2,512,512))
owner(2)
call('FREEALL')
check(234,0)
finish('edge')
