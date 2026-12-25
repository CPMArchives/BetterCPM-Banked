from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
v,variant=sys.argv[1:]
assert variant in ('defer','undo','drain','late')
undo=variant in ('undo','late')
drain=variant=='drain'
p=P('dispatch.mac')
s=p.read_text()
def sub(a,b,n=1):
 global s
 assert a in s,a
 s=s.replace(a,b,n)
# Raw payload writes are never journaled. Test mutations only on metadata calls.
sub('CP 13\n        JR NC,INVALID','CP 14\n        JP NC,INVALID')
sub('JR NC,INVALID','JP NC,INVALID')
sub('FREEALL,BOOT','FREEALL,BOOT,INVALIDATE')
sub('        CALL INVOKE\n        JR RESTORE','''        LD (SAVESP),SP
        XOR A
        LD (PENDING),A
        LD (0AA41H),A
        LD (0AA42H),A
        PUSH HL
        LD A,C
        LD (OPCODE),A
        CP 12
        JR NC,SKIPTX
        ; @enter@
        CALL POINT
        DB 1
SKIPTX: POP HL
        CALL INVOKE
        PUSH AF
        LD A,(OPCODE)
        CP 12
        JR NC,SKIPEND
        CALL POINT
        DB 9
        ; @leave@
        CALL POINT
        DB 10
        LD A,(PENDING)
        OR A
        JP NZ,FINISH
SKIPEND: POP AF
        JR RESTORE
OPCODE: DB 0''')
# Injected cut points within real routines.
for marker,n in [('        LD (IY+0),A\nNEXTU:',2),('RUNDONE: LD (CURSOR),DE\n        LD (NEED),BC',3),('        LD (IY+6),A\n        JP MARKE',4),('        LD (RECENT),IY\n        LD A,(DP)',5),('        CALL DROP\n        POP BC',6),('        CALL EDEL\n        JP DDEL',11),('        LD (IY+0),A\n        JP ISSUE',12),('BUMP:   INC (HL)\n        INC HL',13)]:
 a,b=marker.split('\n')
 sub(marker,a+f'\n        CALL POINT\n        DB {n}\n'+b)
if undo:
 sub('CURSOR: DW 64','CURSOR: DW 96')
 sub('FREEU: DW 65472','FREEU: DW 65440')
 sub('LD B,8\nBSET:', 'LD B,12\nBSET:')
 sub('        JP WREC','        JP LOGWRITE',3)
 # Avoid recursive reentry into owner exit if the recovery sweep exceeds the bound.
logic=(root/'logic.mac').read_text()
if undo:
 logic=logic.replace('; @fire@','''        LD A,(ARMED)
        OR A
        JP NZ,ABANDON
        JP FINISH''').replace('; @undo@','CALL ROLLBACK')
 logic=logic.replace('OVERFLOW: LD A,99','''OVERFLOW: LD A,(0AA43H)
        OR A
        JR Z,CANCEL
        DI
        HALT
CANCEL: LD A,99''')
 logic+=(root/'journal.mac').read_text()
else:
 logic=logic.replace('; @fire@','''        INC A
        LD (PENDING),A
        POP AF
        INC HL
        EX (SP),HL
        RET''')
if drain:
 logic=logic.replace('; @leave@','CALL DRAIN')+"""DRAIN:  CALL FLUSHD
        CALL FLUSHE
        JP FLUSHM
"""
sub('TEMPLATE:',logic+'TEMPLATE:')
sub('; @enter@','CALL BEGIN' if undo else '',2)
sub('; @leave@','CALL DRAIN\n        XOR A\n        LD (ARMED),A' if undo else '',2)
p.write_text(s)
p=P('gen.py')
s=p.read_text().replace("FREEALL BOOT'.split()","FREEALL BOOT DISCARD'.split()")
p.write_text(s)
p=P('run.py')
s=p.read_text().replace("run('q5check','MMS PASS')","run('q5check')")
p.write_text(s)
# Publish handles only after commitment. Caller ignores the output on refusal.
p=P('dispatch.mac')
s=p.read_text()
sub('        LD HL,HISTORY\n        LD DE,0AA38H\n        LD BC,4\n        LDIR\n        OR A','        OR A')
sub('        CALL POINT\n        DB 10','''        LD A,(OPCODE)
        OR A
        JR Z,PUBLISH
        CP 9
        JR NZ,NOREPLY
PUBLISH: POP AF
        PUSH AF
        JR C,NOREPLY
        LD HL,HISTORY
        LD DE,0AA38H
        LD BC,4
        LDIR
NOREPLY: CALL POINT
        DB 10''')
if undo:
 # Model a torn target by merging the first 64 outgoing bytes into
 # the previous image after capturing the full original in the journal.
 sub('        DB 7\n        POP DE','''        DB 7
        LD A,(0AA40H)
        CP 14
        JR NZ,INTACT
        POP HL
        LD DE,01F00H
        LD BC,64
        LDIR
        POP BC
        LD DE,01F00H
        CALL WREC
        CALL POINT
        DB 14
INTACT: POP DE''')
p.write_text(s)
exec(P('../guest.py').read_text().split('start(1);stage')[0])
base=65440 if undo else 65472
def check(addr,n):
 a(f'LD A,({addr})',f'CP {n}','JP NZ,BAD')
def count(n):
 chk('INFO')
 for i,num in [(4,n),(6,n),(0,base-n-2 if n else base)]:
  a(f'LD HL,(AVAIL+{i})',f'LD DE,{num}','OR A','SBC HL,DE','JP NZ,BAD')
def fire(n,op):
 abort=undo and n!=10
 put('0AA40H',n);chk(op,abort);check('0AA42H',n);check('0AA41H',1 if abort else 2)
def guard():
 put('OWNER',2);ref(1);chk('READ');check('0B000H',73);put('OWNER',1)
def init():
 start(1);put('0AA40H',0);put('0AA43H',0)
init();stage('A');chk('BOOT');put('OWNER',2);chk('ALLOC');current();put('0B000H',73);chk('WRITE');save('start')
init();stage('B');guard()
# Match 32 calls and an owner sweep including rollover to the second page.
put('0AC10H',32);mark(230);label('MASS');chk('ALLOC');a('LD HL,0AC10H','DEC (HL)','JR NZ,MASS');mark(231)
chk('FREEALL');mark(232);count(1);guard()
if undo:
 # Release across two already-backed pages. Cancel after the first page rewrite.
 put('0AC10H',32);label('REPEATG');chk('ALLOC');a('LD HL,0AC10H','DEC (HL)','JR NZ,REPEATG')
 fire(8,'FREEALL');chk('DISCARD');ref(34);chk('QUERY');ref(65);chk('QUERY')
 chk('INFO');check('AVAIL+4',33);check('AVAIL+6',33);guard()
 chk('FREEALL');count(1);mark(235)
stage('C')
for n in ([1,2,3,4,5,9,13,7,8,14,10] if undo else [1,2,3,4,5,9,13,10]):
 fire(n,'ALLOC');mark(n+200)
 if undo and n!=10:count(1)
 else:
  current();chk('QUERY');chk('FREE')
guard();count(1)
stage('D')
chk('ALLOC');current();fire(11,'FREE');chk('QUERY',not undo)
if undo:chk('FREE')
chk('ALLOC');chk('ALLOC');current();fire(6,'FREEALL');chk('QUERY',not undo)
if undo:count(3);chk('FREEALL')
count(1);guard();mark(233)
if undo:
 # More than 20 bitmap writebacks. Undo, then verify fresh page access.
 word('SIZE',0);put('SIZE+2',44);chk('ALLOC',True);check('0AA42H',99)
 init();chk('DISCARD');count(1);guard();mark(234)
# Abandon the interrupted transfer and return through BIOS, never to this transient.
stage('E');chk('ALLOC');current();put('0B000H',91);chk('WRITE')
put('NEWHO',2);put('0AA43H',1);put('0AA40H',10 if variant=='late' else 12);mark(250);a('CALL TRANSFER','JP BAD')
save('bench')
init();stage('F')
if drain or undo:chk('DISCARD')
guard();count(1 if variant=='undo' else 2)
if not undo:
 # Guard 1, 32 mass allocations, 8 completed ALLOC injections, 3 FREE cases,
 # one more allocation at 45, then transfer issues 46.
 put('OWNER',2);ref(46);chk('READ');check('0B000H',91)
else:
 put('OWNER',1);ref(70);chk('QUERY',True)
 put('OWNER',2);ref(71)
 if variant=='late':chk('READ');check('0B000H',91)
 else:chk('QUERY',True)
put('OWNER',2);chk('FREEALL');count(0);mark(252)
# Negative control at end only: discard dirty buffers, never reuse damaged state.
chk('ALLOC');current();chk('QUERY');chk('DISCARD');chk('QUERY',not undo)
if undo:
 chk('FREE');count(0);mark(253)
else:mark(254)
save('edge')
