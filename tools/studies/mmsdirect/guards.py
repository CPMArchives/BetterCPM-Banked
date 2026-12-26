"""Same instrumentation outside the timing brackets in both arms."""
from pathlib import Path as P
p=P('gen.py')
s=p.read_text()
guard="""        PUSH BC
        LD HL,(OUTFROM+1)
        LD DE,0ADF9H
        OR A
        SBC HL,DE
        LD (0B930H),HL
        LD B,H
        LD C,L
        EX DE,HL
        LD DE,0B900H
        LDIR
        POP BC
"""
check="""        LD BC,(0B930H)
        LD HL,0ADF9H
        LD DE,0B900H
UNCHG:  LD A,(DE)
        CP (HL)
        JP NZ,BAD
        INC DE
        INC HL
        DJNZERO EQU 0
        DEC C
        JR NZ,UNCHG
        LD A,207
        OUT (115),A
""".replace("        DJNZERO EQU 0\n","")
s=s.replace("  body,sy=asm(name","""  if name=='mix':
   text=text.replace('COMMON: CALL MAKE\\n','COMMON: CALL MAKE\\n'+"""+repr(guard)+""").replace('CHECKF: PUSH AF\\n','CHECKF: PUSH AF\\n'+"""+repr(check)+""")
  body,sy=asm(name""")
p.write_text(s)
p=P('hi.mac')
s=p.read_text().replace('        LD A,223','''        LD HL,0ADF9H
        LD DE,0B900H
        LD BC,12
        LDIR
        LD A,223''').replace('NOPTR:', '''NOPTR:  PUSH DE
        LD HL,0ADF9H
        LD DE,0B900H
        LD B,12
MAPKEEP:LD A,(DE)
        CP (HL)
        JP NZ,FAILHI
        INC HL
        INC DE
        DJNZ MAPKEEP
        POP DE
        LD A,207
        OUT (115),A''')
p.write_text(s)
