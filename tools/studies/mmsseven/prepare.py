from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
parent=root.parent/'mmsind'
variant=sys.argv[2]
assert variant in ('base','pack','fast','tuned')
def run(path,src=None):
 exec(compile(src if src is not None else path.read_text(),str(path),'exec'),{'__file__':str(path)})
s=(parent/'build.py').read_text()
def swap(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
if variant!='base':
 for a,b in [('4608-86-64,86,64','4608-57-57,57,57'),('12960-240-180,240,180','12960-160-160,160,160'),('0AC12H\',180','0AC12H\',1710'),('12960-180-255-192,255,192,3060,3060','12960-1710-255-255,255,255,4590,4590'),('ref(3060)','ref(4590)'),('180-180-180,180,180','180-160-160,160,160'),('32-6-4,6,4','32-4-4,4,4'),('65-6-5,6,5','65-4-4,4,4'),('2880-240-180,240,180','2880-160-160,160,160'),('65472-540,180,180','65472-500,160,160')]:
  swap(a,b)
 # 72 alternating objects keep both controls aligned and force extent page growth.
 for a,b in [('0AC10H\',32','0AC10H\',36'),('32-4-4,4,4,32,32','36-4-4,4,4,36,36'),('4097','4609'),('65-4-4,4,4,33,65','73-4-5,4,5,37,73'),('4224','4736')]:swap(a,b)
else:
 for a,b in [('0AC10H\',32','0AC10H\',36'),('32-6-4,6,4,32,32','36-6-5,6,5,36,36'),('4097','4609'),('65-6-5,6,5,33,65','73-6-5,6,5,37,73'),('4224','4736')]:swap(a,b)
# Exercise the last legal byte of a partial trailing record as well as each extent.
swap("offset(4609);chk('WRITE',True)","mark(244);offset(4609);chk('WRITE',True)")
swap("chk('FREE');chk('QUERY',True);info", "mark(245);chk('FREE');chk('QUERY',True);info")
exec((root/'extra.py').read_text())
s=extra(s,variant)
run(parent/'build.py',s)
run(parent/'coalesce.py')
if variant=='base':sys.exit()
p=P('dispatch.mac')
s=p.read_text()
swap('LD A,12\n        CALL NEWPAGE','LD A,18\n        CALL NEWPAGE')
swap('LD A,16\n        CALL NEWPAGE','LD A,18\n        CALL NEWPAGE')
swap('LD B,12\n','LD B,18\n')
swap('LD DE,10\n','LD DE,7\n')
swap('LD DE,8\nEHUNT','LD DE,7\nEHUNT')
swap('10-byte descriptor','seven-byte descriptor')
s=s[:s.index('        LD HL,SIZE\n        PUSH IY')]+s[s.index('NEXTU:'):]
s=s[:s.index('QUERY:')]+'''QUERY:  CALL LOOK
        RET C
        PUSH IY
        POP HL
        LD DE,0AA16H
        LD BC,5
        LDIR
        CALL MEASURE
        LD (0AA1BH),HL
        LD (0AA1DH),A
        OR A
        RET
; Units in BC, byte length in A:HL. The head is the final logical run.
MEASURE: LD L,(IY+8)
        LD H,(IY+9)
        CALL GETEXT
        LD A,(IX+0)
        LD (TAIL),A
        LD C,(IX+3)
        LD B,(IX+4)
MSNEXT: LD A,(IX+6)
        OR A
        JR Z,MSEND
        LD H,A
        LD L,(IX+5)
        PUSH BC
        CALL GETEXT
        POP HL
        LD E,(IX+3)
        LD D,(IX+4)
        ADD HL,DE
        LD C,L
        LD B,H
        JR MSNEXT
MSEND:  LD H,B
        LD L,C
        DEC HL
        LD A,H
        LD H,L
        LD L,0
        SRL A
        RR H
        RR L
        LD DE,TAIL
        EX DE,HL
        PUSH AF
        LD A,(HL)
        ADD A,E
        LD L,A
        LD H,D
        JR NC,MSOK
        INC H
        JR Z,MSCARRY
MSOK:   POP AF
        OR A
        RET
MSCARRY: POP AF
        INC A
        OR A
        RET
TAIL:   DB 0
'''+s[s.index('TRANSFER:'):]
i=s.index('        LD L,(IY+5)',s.index('ACCESS:'))
s=s[:i]+'''        CALL MEASURE
        LD DE,(OFFSET)
        OR A
        SBC HL,DE
        LD DE,OFFSET+2
        EX DE,HL
        SBC A,(HL)
        RET C
        OR D
        OR E
        JP Z,ERROR
        LD E,C
        LD D,B
'''+s[s.index('        LD HL,(OFFSET)',i):]
swap('(IY+8)','(IY+5)')
swap('(IY+9)','(IY+6)')
swap('        LD (IX+0),1','''        LD HL,(NEED)
        LD A,H
        OR L
        LD A,128
        JR NZ,SETTAIL
        LD A,(SIZE)
        DEC A
        AND 127
        INC A
SETTAIL: LD (IX+0),A''')
p.write_text(s)
if variant in ('fast','tuned'):run(root/'optimize.py')
if variant=='tuned':run(root/'tune.py')
