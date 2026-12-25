# Use the same plan when only the last few slots remain mid-request.
s=s.replace('        LD (SFLAG),A\n        LD HL,(NEED)','        LD (SFLAG),A\nRECHECK: LD HL,(NEED)')
s=s.replace('        JP NZ,NEXTU\n        JP ISSUE','''        JP Z,ISSUE
        LD A,(SFLAG)
        OR A
        JP NZ,NEXTU
        JP RECHECK''')
s=s.replace('        XOR A\n        CALL PLAN\n        JP C,ROLL','        LD HL,0\n        CALL PLAN\n        JP C,ROLL')
s=s[:s.index('MXWALK:')]+'''MXWALK: LD HL,(EXTS)
        LD (SEEN),HL
'''+s[s.index('SOLD:'):]
s=s.replace('MXSTART: PUSH HL\n        CALL MXSLOT','''MXSTART: PUSH HL
        LD HL,(SEEN)
        INC HL
        LD (SEEN),HL
        DEC HL
        PUSH DE
        CALL HOWMANY
        POP DE
        JP Z,SLAST
        CALL MXSLOT''').replace('JR Z,MXBYTE','JP Z,MXBYTE').replace('JR NC,MXNEXT','JP NC,MXNEXT').replace('JR Z,MXUSED','JP Z,MXUSED')
s=s.replace('SLOTS:  LD HL,4590\n        LD DE,(EXTS)','''SEEN:   DW 0
SLAST:  POP HL
        PUSH DE
        LD HL,(FREEU)
        LD BC,(MXCAP)
        OR A
        SBC HL,BC
        ADD HL,DE
        CALL PLAN
        POP DE
        RET C
        ADD HL,DE
        JP MXOUT
SLOTS:  LD HL,(EXTS)
HOWMANY: EX DE,HL
        LD HL,4590''')
s=s.replace('PLAN:   LD (SSKIP),A','PLAN:   LD (SSKIP),HL').replace('SSKIP: DB 0','SSKIP: DW 0')
s=s.replace('        LD A,(SSKIP)\n        OR A\n        JR NZ,SMIX','        LD BC,(SSKIP)\n        LD A,B\n        OR C\n        JR NZ,SMIX')
s=s.replace('SFREE:  LD A,(SSKIP)\n        OR A\n        JR Z,SUSE\n        XOR A\n        LD (SSKIP),A','''SFREE:  PUSH HL
        LD HL,(SSKIP)
        LD A,H
        OR L
        JR Z,SUNIT
        DEC HL
        LD (SSKIP),HL
        POP HL''').replace('SUSE:   INC DE','SUNIT:  POP HL\nSUSE:   INC DE')
s=s.replace('JR Z,SPBYTE','JP Z,SPBYTE')
