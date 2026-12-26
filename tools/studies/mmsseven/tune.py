from pathlib import Path
p=Path('dispatch.mac')
s=p.read_text()
def swap(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
# Save successful lookups, independent of whether the extent is contiguous.
swap('        RET Z\nLMISS:', '''        JR NZ,LMISS
        LD (RECENT),IY
        LD A,(DP)
        LD (LASTPAGE),A
        OR A
        RET
LMISS:''')
# Never consult this cache before validating the owner and complete serial.
# The experiment has no in-place resize. Such changes would need invalidation.
swap('MEASURE: LD L,(IY+5)', '''MEASURE: LD HL,(0AA30H)
        LD DE,(CACHED)
        OR A
        SBC HL,DE
        JR NZ,REMETER
        LD HL,(0AA32H)
        LD DE,(CACHED+2)
        SBC HL,DE
        JR NZ,REMETER
        LD HL,(CLEN)
        LD A,(CLEN+2)
        LD BC,(CUNITS)
        RET
CACHED: DW 0,0
CLEN:   DB 0,0,0
CUNITS: DW 0
REMETER: LD L,(IY+5)''')
swap('MSOK:   POP AF\n        OR A\n        RET\nMSCARRY: POP AF\n        INC A\n        OR A\n        RET','''MSOK:   POP AF
        JR STORELEN
MSCARRY: POP AF
        INC A
STORELEN: LD (CLEN),HL
        LD (CLEN+2),A
        LD (CUNITS),BC
        EX DE,HL
        LD HL,(0AA30H)
        LD (CACHED),HL
        LD HL,(0AA32H)
        LD (CACHED+2),HL
        EX DE,HL
        OR A
        RET''')
# Free each run with register inputs. Fast single-unit case.
swap('NOMIN:  LD HL,(FREEU)\n        LD BC,(NUNIT)','''NOMIN:  LD BC,(NUNIT)
        JR UPDATEFREE
REGFREE: LD HL,(CURSOR)
        LD A,H
        OR L
        JR Z,REGLOW
        SBC HL,DE
        JR C,UPDATEFREE
REGLOW: LD (CURSOR),DE
UPDATEFREE: LD HL,(FREEU)''')
i=s.index('DROP:   LD L,(IY+5)')
s=s[:i]+'''DROP:   LD L,(IY+5)
        LD H,(IY+6)
        LD A,H
        OR A
        JP Z,DDEL
DLOOP:  LD A,(EP)
        CP H
        JR Z,HOTEXT
        CALL GETEXT
        JR DOFREE
HOTEXT: LD H,01BH
        PUSH HL
        POP IX
DOFREE: LD E,(IX+1)
        LD D,(IX+2)
        LD C,(IX+3)
        LD B,(IX+4)
        LD A,B
        OR A
        JR NZ,MULTI
        DEC C
        JR NZ,SEVERAL
        EX DE,HL
        CALL GIVE
        JR RELEASED
SEVERAL: INC C
MULTI:  CALL REGFREE
RELEASED: LD H,(IX+6)
        LD A,H
        OR A
        JR NZ,CHAINED
        CALL EDEL
        JP DDEL
CHAINED: LD L,(IX+5)
        PUSH HL
        CALL EDEL
        POP HL
        JR DLOOP
'''+s[s.index('ERROR:  SCF'):]
# Faster bit lookup using a table in the spare half of the bitmap buffer page.
swap('BOOT:   LD A,1','''MASKS:  DB 1,2,4,8,16,32,64,128
BOOT:   LD HL,MASKS
        LD DE,01C80H
        LD BC,8
        LDIR
        LD A,1''')
i=s.index('INMAP:  LD D,H')
s=s[:i]+'''INMAP:  EX DE,HL
        LD A,E
        AND 7
        OR 080H
        LD L,A
        LD H,01CH
        LD B,(HL)
        LD A,D
        AND 3
        RRCA
        RRCA
        RRCA
        LD L,A
        LD A,E
        RRCA
        RRCA
        RRCA
        AND 31
        OR L
        LD L,A
        LD A,B
        RET
'''+s[s.index('TAKEU:'):]
p.write_text(s)
