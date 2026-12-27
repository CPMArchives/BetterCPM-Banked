# Read live bank state, render through the unmodified TDEMO primitives.
demo=(R/'sdk/banked/tcap/demo.mac').read_text()
body+='SHOW:\n'+home+'''        LD HL,074A0H
        LD DE,SNAP
        LD BC,96
        LDIR
        LD HL,07EB0H
        LD BC,80
        LDIR
'''+back+'''        LD A,(SNAP+175)
        DEC A
        JR Z,VIEW
        LD DE,OFFMSG
        JP PRINT
VIEW:   LD A,(SNAP+95)
        CP 'D'
        LD HL,QNAME
        JR NZ,NAMEOK
        LD HL,DNAME
NAMEOK: LD DE,NAMEOUT
        LD BC,6
        LDIR
        LD A,(080H)
        CP 8
        LD A,126
        JR C,SELECT
        LD A,(088H)
        CP 65
        JR C,SELECT
        CP 91
        JR NC,SELECT
        ADD A,32
SELECT: LD (SOURCE),A
        LD HL,SETQ+208-32
        LD A,(SNAP+95)
        CP 'D'
        JR NZ,BASEOK
        LD HL,SETD+208-32
BASEOK: LD A,(SOURCE)
        LD E,A
        LD D,0
        ADD HL,DE
        LD A,(HL)
        LD (TRANS),A
        LD HL,SNAP-32
        ADD HL,DE
        LD A,(HL)
        BIT 7,A
        JR NZ,MACRO
        LD (TRANS),A
        JR DRAW
MACRO:  AND 127
        LD E,A
        LD HL,SNAP+96
        ADD HL,DE
        LD B,(HL)
        INC HL
        LD DE,FULL
MORE:   LD A,(HL)
        INC HL
        CP 13
        JR NZ,NORM
        LD A,60
        LD (DE),A
        INC DE
        LD A,67
        LD (DE),A
        INC DE
        LD A,82
        LD (DE),A
        INC DE
        LD A,62
NORM:   LD (DE),A
        INC DE
        DJNZ MORE
        LD HL,FULL
        LD DE,PREVIEW
        LD BC,19
        LDIR
        LD HL,SHADOW
        LD DE,STATEOUT
        LD BC,23
        LDIR
DRAW:
'''
for i,row in enumerate(q[:4]):
    body+=f'        LD HL,ROW{i}\n        LD B,{len(row)}\n        CALL FILLKEYS\n'
body+='''        CALL TR_BEGIN
        OR A
        JP NZ,PLAIN
        LD HL,ROOTMSG
        CALL LIST
        LD BC,0510H
        LD DE,0A30H
        CALL OPEN
        LD HL,BOX
        CALL LIST
WAITKEY:CALL KEY
        CP 27
        JR Z,LEAVE
        CP 13
        JR NZ,WAITKEY
        LD BC,0810H
        LD DE,0630H
        CALL OPEN
        LD HL,DETAIL
        CALL LIST
        CALL KEY
        CALL CLOSE
        JR WAITKEY
LEAVE:  CALL CLOSE
        JP DONE
FILLKEYS:
        LD E,(HL)
        LD D,0
        PUSH HL
        LD HL,SNAP-32
        ADD HL,DE
        LD A,(HL)
        POP HL
        BIT 7,A
        JR Z,STORE
        LD A,42
STORE:  LD (HL),A
        INC HL
        INC HL
        DJNZ FILLKEYS
        RET
PLAIN:  LD HL,BOX
        CALL LINES
        LD HL,DETAIL
        CALL LINES
        JP 0
LINES:  LD A,(HL)
        CP 255
        RET Z
        INC HL
        INC HL
        INC HL
PL:     LD A,(HL)
        INC HL
        OR A
        JR Z,NL
        PUSH HL
        LD E,A
        LD C,6
        CALL 5
        POP HL
        JR PL
NL:     PUSH HL
        LD DE,CRLF
        LD C,9
        CALL 5
        POP HL
        JR LINES
CRLF:   DB 13,10,'$'
OFFMSG: DB 'Keyboard filter inactive',13,10,'$'
QNAME:  DB 'QWERTY'
DNAME:  DB 'Dvorak'
SHADOW: DB 'Macro shadows character'
SNAP:   DS 176,0
ROOTMSG:DB 2,16,1,'Keyboard assignments   /   live session',0
        DB 17,16,0,'Enter  Full definition     Esc  Close',0,255
BOX:    DB 0,0,2,'{----------------------------------------------}',0
        DB 1,0,0,'  US QWERTY  to  '
NAMEOUT:DB '      ','     * macro',0
'''
for i,row in enumerate(q[:4]):
    body+=f"        DB {i+2},0,0,'{' '*(3+i)}'\nROW{i}:\n"+db(' '.join(row).encode()+b'\0')
body+='''        DB 6,0,0,'  Key  '
SOURCE: DB 0,'     Translated  '
TRANS:  DB 0,0
        DB 7,0,0,'  Macro  '
PREVIEW:DB '(none)             ',0
        DB 8,0,0,'  '
STATEOUT:DB 'No active macro        ',0
'''
def border(n):
    return ''.join(f"        DB {i},0,2,'|',0,{i},47,2,'|',0\n" for i in range(1,n))+f"        DB {n},0,2,'~---------------------------------------------->',0,255\n"
body+=border(9)+'''DETAIL: DB 0,0,2,'{----------------------------------------------}',0
        DB 1,2,1,'Literal definition',0
        DB 2,2,0
FIRST:  DS 40,32
        DB 0,3,2,0
SECOND: DS 40,32
        DB 0,4,2,0,'Any key to return',0
'''+border(5)+'''FULL:   DS 81,32
'''
body=body.replace('DRAW:\n','''DRAW:   LD HL,FULL
        LD DE,FIRST
        LD BC,40
        LDIR
        LD DE,SECOND
        LD BC,40
        LDIR
''')
body+=demo[demo.index('DONE:   CALL'):demo.index('PLAIN:  LD DE,INFO')]+"""        JP 0
ERR:    DB 'Terminal unavailable',13,10,'$'
"""
body+=(R/'src/utilities/common/tcap2.inc').read_text()+'\n'+(R/'sdk/banked/tcap/regions.inc').read_text()+'\n'
body=body.replace('JR PRINT','JP PRINT')
body=body.replace('        INC HL\n        INC HL\n        INC HL\nPL:', '''        INC HL
        INC HL
        LD A,(HL)
        INC HL
        CP 2
        JR NZ,PL
SKIP:   LD A,(HL)
        INC HL
        OR A
        JR NZ,SKIP
        JR LINES
PL:''')
