from pathlib import Path as P
def read(n):return P(n).read_text()
def save(n,s):P(n).write_text(s)
def cut(s,a,b,t):return s[:s.index(a)]+t+s[s.index(b,s.index(a)):]
# DE supplies a unique private key. The old physical-position hint is invalid.
s=read('core.mac').replace('ALLOC:  LD (CEILING+1),HL','ALLOC:  LD (CEILING+1),HL\n        LD (HANDLE),DE')
s=cut(s,'FITS:', '        POP HL\n        PUSH HL\n        PUSH BC','FITS:\n')
s=s.replace('MATCH:  LD (HINT+1),HL','MATCH:').replace('        RET Z\n        PUSH DE\n        CALL FWD','        JR Z,FREED\n        PUSH DE\n        CALL FWD').replace('FREED:  OR A','FREED:  LD HL,(LIMIT)\n        OR A')
s=cut(s,'        PUSH HL\nHINT:', 'MISS:','')
save('core.mac',s)
def layout(s):
 return s.replace('7894','7928').replace('7904','7936').replace('LD DE,-10','LD DE,-8').replace('(IX+8)','(IX+3)').replace('(IX+9)','(IX+7)').replace('(IX+7),A\n        LD (DE),A\n        INC HL\n        INC DE\n        LD A,(HL)\n        LD (IX+3)','(IX+2),A\n        LD (DE),A\n        INC HL\n        INC DE\n        LD A,(HL)\n        LD (IX+3)')
s=layout(read('services.mac'))
s=cut(s,'COMMIT:', '        LD HL,(SIZE)\n        LD (IX+4)','COMMIT:')
s=s.replace('LD L,(IX+2)\n        LD H,(IX+3)','PUSH IX\n        POP HL')
s=s.replace('        LD HL,(REPL)\n        JP COMMIT','        JP RETAG')
s=cut(s,'PTR:','        EX DE,HL\n        LD HL,7936','''PTR:    LD L,A
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
''')
s=s.replace('        CALL OBTAIN','        LD A,2\n        LD (HELD),A\n        CALL OBTAIN')
save('services.mac',s)
d=layout(read('dispatch.mac')).replace('CP 224','CP 255')
# A fresh slot is empty. RESIZE reserves address+1 until the old object is freed.
d=d.replace('        JP KA','''        PUSH IX
        POP DE
        LD A,(HELD)
        CP 2
        JP NZ,KA
        INC DE
        JP KA
; KF returned one past the last extent. Walk backward over key fields.
RETAG:  PUSH IX
        POP DE
        INC DE
TAGNEXT: LD A,H
        CP 16
        JR NZ,TAGMORE
        LD A,L
        OR A
        JP Z,COMMIT
TAGMORE: LD BC,-2
        ADD HL,BC
        LD A,(HL)
        CP D
        DEC HL
        JR NZ,TAGSKIP
        LD A,(HL)
        CP E
        JR NZ,TAGSKIP
        DEC (HL)
TAGSKIP: LD BC,-4
        ADD HL,BC
        JR TAGNEXT''')
# Fast guess, validate all bytes, then scan low bytes with an unindexed load.
d=cut(d,'LOOK:', 'LASTID:', '''LOOK:   PUSH BC
        PUSH HL
        LD A,(HL)
        OR A
        JR Z,SLOW
        LD E,A
        LD A,(WIDTH)
        CP E
        JR C,SLOW
        LD A,E
        LD (GUESS),A
        CALL PTR
        PUSH HL
        POP IX
        POP HL
        PUSH HL
        CALL TESTID
        JR NZ,SLOW
        LD A,(GUESS)
        JR GOTID
SLOW:   POP DE
        LD A,(WIDTH)
        LD B,A
        LD A,(DE)
        LD C,A
        LD (PROBE+1),DE
        LD DE,-8
        LD HL,7929
SCAN:   LD A,C
        CP (HL)
        JR NZ,SKIP
        PUSH HL
        DEC HL
        PUSH HL
        POP IX
PROBE:  LD HL,0
        CALL TESTID
        LD DE,-8
        POP HL
        JR Z,HITID
SKIP:   ADD HL,DE
        DJNZ SCAN
        POP BC
        SCF
        RET
HITID:  LD A,(WIDTH)
        SUB B
        INC A
        PUSH HL
GOTID:   POP HL
        POP BC
        OR A
        RET
GUESS:  DB 0
TESTID: LD A,(IX+0)
        AND 127
        JR NZ,LIVEID
        INC A
        RET
LIVEID: LD D,A
        LD A,(OWNER)
        CP D
        RET NZ
'''+''.join(f'''        LD A,(HL)
        CP (IX+{i})
        RET NZ
        INC HL
''' for i in (1,2,3,7))+'''        RET
''')
# Return internal key at the previous private query offsets.
d=d.replace('        LDIR\n        XOR A\n        LD (DE),A','        LDIR\n        LD (0AA18H),IX\n        XOR A\n        LD (DE),A')
save('dispatch.mac',d)
g=read('gen.py').replace('LD HL,7584','LD HL,7680').replace('LD DE,7585','LD DE,7681').replace('LD BC,319','LD BC,255').replace('0x71b','0x788').replace('0xf1b','0xf88')
save('gen.py',g)
if P('cp.mac').exists():save('cp.mac',read('cp.mac').replace('0F1BH','0F88H'))
