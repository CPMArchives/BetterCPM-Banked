"""Postprocess disposable Option D fixtures before Z80 assembly."""
from pathlib import Path as P
import sys
assert sys.argv[1] in ('direct','translate')
if sys.argv[1]=='translate':sys.exit()
p=P('prefix.mac')
s=p.read_text()
# Private scratch for the handles that COPY exchanges and RESIZE replaces.
p.write_text(s[:s.index('EMIT:')]+'''HANDLES: DS 12,0
DESTX:  DW 0
GETFOUR:LDI
        LDI
        LDI
        LDI
        RET
GETSIZE:LDI
        LDI
        LDI
        LD B,(HL)
        INC HL
        INC B
        DEC B
        RET
        DS 0400H-$,0
''')
p=P('dispatch.mac')
s=p.read_text()
def cut(a,b,x):
 global s
 i=s.index(a)
 s=s[:i]+x+s[s.index(b,i):]
cut('PACKET:','        POP BC\n        LD A,(OWNER)', '''PACKET: LD HL,0AA00H
        LD A,(PUB)
        OR A
        JR NZ,BOUNDX
        LD HL,0AA00H
        LD DE,OWNER
        LD BC,18
        LDIR
BOUNDX:
''')
cut('ENDCALL:PUSH AF','        ; @app@','ENDCALL:PUSH AF\n')
cut('API:    XOR A','        LD (SIX+2),IX','API:    ')
cut('        LD (WBUF+18),HL','        JP BYTES','''        LD DE,(DESTX)
        EX DE,HL
        LD (HL),E
        INC HL
        LD (HL),D
        INC HL
        LD (HL),A
        INC HL
        LD (HL),0
        INC HL
        PUSH HL
        LD DE,4
        ADD HL,DE
        LD A,(IY+0)
        AND 128
        RLCA
        LD (HL),A
        POP DE
        LD H,B
        LD L,C
''')
s=s.replace('LD DE,WBUF+18','LD DE,(DESTX)').replace('(DESTX+1)','(DESTX)')
s=s.replace('LD DE,WBUF+56','LD DE,(DESTX)')
for off in [48,50,52,56]:s=s.replace('WBUF+'+str(off),'HANDLES+'+str(off-48))
cut('        ADD A,A\n        ADD A,A\n        LD L,A\n        LD H,0\n        PUSH DE\n        LD DE,FORM','TEMPLATE:', '''        LD L,A
        LD H,0
        PUSH DE
        LD DE,FORM
        ADD HL,DE
        POP DE
        LD A,(HL)
        CP B
        JR NZ,INVALIDX
        LD H,0
        LD L,B
        ADD HL,DE
        DEC HL
        DEC HL
        DEC HL
        LD A,H
        CP 0FDH
        JR NC,INVALIDX
        LD A,(0B820H)
        LD (OWNER),A
        EX DE,HL
        PUSH BC
        LD A,C
        CALL PARSE
        POP BC
        RET C
        LD (DESTX),HL
BASEX:  LD DE,0
        RET
INVALIDX: SCF
        RET
; HL advances only through the selected inputs. A holds the selector.
PARSE:  CP 10
        JR C,SMALL
        CP 13
        JR Z,HANDLEX
        OR A
        RET
SMALL:  OR A
        JR Z,NEWSIZE
        CP 8
        JR Z,NEWSIZE
HANDLEX:LD DE,HANDLES
        CALL GETFOUR
        CP 1
        RET Z
        CP 6
        RET Z
        CP 9
        JR Z,NEWOWNER
        CP 7
        JR Z,RESIZEX
        CP 5
        JR NZ,SPANX
        CALL GETFOUR
SPANX:  LD DE,OFFSET
        CALL GETSIZE
        JR NZ,INVALIDX
        CP 5
        JR NZ,COUNTX
        LD DE,TOFF
        CALL GETSIZE
        JR NZ,INVALIDX
COUNTX: LD DE,LENGTH
        LDI
        LDI
        CP 13
        RET Z
        CP 4
        JR C,LOCALX
        LD B,A
        LD A,(HL)
        INC HL
        OR (HL)
        INC HL
        JR NZ,INVALIDX
        LD A,B
        CP 5
        RET Z
        LD A,(HL)
        LD (VALUE),A
        OR A
        RET
LOCALX: LDI
        LDI
        OR A
        RET
NEWOWNER: LD A,(HL)
        INC HL
        LD (NEWHO),A
        OR A
        RET
RESIZEX: CALL NEWSIZE
        RET C
        LD HL,HANDLES+8
        RET
NEWSIZE: LD DE,SIZE
        CALL GETSIZE
        SCF
        RET NZ
        OR A
        RET
FORM:   DB 10,6,192,192,15,22,15
        DB 10,10,11,29,2,6,14
''')
assert 'WBUF' not in s
p.write_text(s)
