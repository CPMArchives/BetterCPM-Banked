"""Transform only the generated lab service. Preserve parent and production sources."""
from pathlib import Path
p=Path('dispatch.mac')
s=p.read_text()
def swap(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
# Maintain first possible nonfull page. A deletion can lower either hint.
swap('NEWPAGE: LD L,1','NEWPAGE:')
for k in 'DE':
 name='NEWD' if k=='D' else 'NEWEXT'
 hi='014H' if k=='D' else '017H'
 swap(name+':   LD H,014H' if k=='D' else name+': LD H,017H',
 f'''HINT{k}: DB 1
{name}: LD H,{hi}
        LD A,(HINT{k})
        LD L,A''')
 swap(f'        CALL NEWPAGE\n        RET C\n        CALL {k}LOAD',f'''        CALL NEWPAGE
        RET C
        LD (HINT{k}),A
        CALL {k}LOAD''')
 swap(f'        DEC (HL)\n        JP NZ,MARK{k}',f'''        LD A,(HINT{k})
        CP L
        JR C,MIN{k}
        LD A,L
        LD (HINT{k}),A
MIN{k}:   DEC (HL)
        JP NZ,MARK{k}''')
 # Write back before replacing an existing page with a fresh zero page.
 swap(f'LD ({k}P),A\n        '+('JR NPCLEAR' if k=='D' else 'INC D'),f'''PUSH AF
        PUSH BC
        PUSH DE
        CALL FLUSH{k}
        POP DE
        POP BC
        POP AF
        LD ({k}P),A
        '''+('JR NPCLEAR' if k=='D' else 'INC D'))
 swap(f'MARK{k}:  LD A,(BATCH)\n        OR A\n        JP Z,{k}WRITE',f'MARK{k}:  LD A,1\n        OR A')
swap('        CALL DWRITE\n        LD HL,HISTORY','        CALL MARKD\n        LD HL,HISTORY')
swap('        JP EWRITE\nGETEXT:', '        JP MARKE\nGETEXT:')
# Reuse the byte pointer and rotate a mask along a contiguous run.
s=s[:s.index('NEXTU:')]+'''NEXTU:  CALL TAKEU
        JP C,ROLL
        LD (FIRSTU),HL
        INC HL
        EX DE,HL
        LD BC,(NEED)
        DEC BC
        LD A,B
        OR C
        JR Z,RUNDONE
RUNMAP: PUSH BC
        EX DE,HL
        CALL BITPTR
        POP BC
RUNBIT: PUSH AF
        AND (HL)
        JR NZ,STOPRUN
        POP AF
        PUSH AF
        OR (HL)
        LD (HL),A
        INC DE
        DEC BC
        LD A,B
        OR C
        JR Z,STOPRUN
        POP AF
        RLCA
        JR NC,RUNBIT
        INC L
        BIT 7,L
        JR Z,RUNBIT
        JR RUNMAP
STOPRUN: POP AF
RUNDONE: LD (CURSOR),DE
        LD (NEED),BC
        LD HL,(FIRSTU)
        EX DE,HL
        OR A
        SBC HL,DE
        LD (NUNIT),HL
        DEC HL
        EX DE,HL
        LD HL,(FREEU)
        OR A
        SBC HL,DE
        LD (FREEU),HL
        CALL NEWEXT
        JR C,UNDO
        LD HL,(NEED)
        LD A,H
        OR L
        JR NZ,NEXTU
        JP ISSUE
'''+s[s.index('UNDO:'):]
s=s[:s.index('FREERUN:')]+'''FREERUN: LD DE,(FIRSTU)
FASTFREE: LD HL,(CURSOR)
        LD A,H
        OR L
        JR Z,LOWER
        SBC HL,DE
        JR C,NOMIN
LOWER:  LD (CURSOR),DE
NOMIN:  LD HL,(FREEU)
        LD BC,(NUNIT)
        ADD HL,BC
        LD (FREEU),HL
FRMAP:  EX DE,HL
        PUSH BC
        CALL BITPTR
        POP BC
FRBIT:  PUSH AF
        CPL
        AND (HL)
        LD (HL),A
        INC DE
        DEC BC
        LD A,B
        OR C
        JR Z,FRDONE
        POP AF
        RLCA
        JR NC,FRBIT
        INC L
        BIT 7,L
        JR Z,FRBIT
        JR FRMAP
FRDONE: POP AF
        OR A
        RET
'''+s[s.index('DROP:'):]
# Quickly match the common freshly issued slot on the current metadata page.
swap('        CALL MARKD\n        LD HL,HISTORY','''        LD (RECENT),IY
        LD A,(DP)
        LD (LASTPAGE),A
        CALL MARKD
        LD HL,HISTORY''')
swap('LOOK:   LD A,(DP)','''RECENT: DW 0
LASTPAGE: DB 0
LOOK:   LD A,(DP)
        OR A
        JR Z,SCANALL
        LD HL,LASTPAGE
        CP (HL)
        JR NZ,SCANALL
        LD IY,(RECENT)
        LD A,(OWNER)
        CP (IY+0)
        JR NZ,SCANALL
        LD HL,0AA30H
        LD A,(IY+1)
        CP (HL)
        JR NZ,SCANALL
        INC HL
        LD A,(IY+2)
        CP (HL)
        JR NZ,SCANALL
        INC HL
        LD A,(IY+3)
        CP (HL)
        JR NZ,SCANALL
        INC HL
        LD A,(IY+4)
        CP (HL)
        RET Z
SCANALL: LD A,(DP)''')
p.write_text(s)
