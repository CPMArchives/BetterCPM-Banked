; Cooperative Z80 client. Include tcap2.inc once as well.
; Frame bytes: top, left, rows, cols, owner, parent cursor (col,row).
TR_BEGIN:
        LD A,(TR_ID)
        OR A
        JP NZ,TR_BUSY
        CALL T2_OPEN
        OR A
        JP NZ,TR_LOST
        LD DE,4
        ADD HL,DE
        LD A,(HL)
        CP 24
        JP NZ,TR_LOST
        INC HL
        LD A,(HL)
        CP 80
        JP NZ,TR_LOST
        INC HL
        LD A,(HL)
        LD (TR_FLAGS),A
        AND 7
        CP 7
        JP NZ,TR_LOST
        LD A,(TR_SERIAL)
        CP 255
        JP Z,TR_BUSY
        CALL TR_QUERY
        LD (TR_GRAPH),A
        LD A,6
        CALL T2_EMIT
        OR A
        JP NZ,TR_LOST
        LD A,1
        CALL T2_EMIT
        OR A
        JP NZ,TR_LOST
        LD HL,TR_CELLS
        LD DE,TR_CELLS+1
        LD BC,1919
        LD (HL),32
        LDIR
        LD HL,0
        LD (TR_CURSOR),HL
        LD (TR_ROOT),HL
        LD HL,05018H
        LD (TR_ROOT+2),HL
        LD IX,TR_ROOT
        JP TR_BIND
TR_BUSY: LD A,4
        RET
TR_BAD: LD A,3
        RET
TR_LOST: XOR A
        LD (TR_ID),A
        INC A
        RET

; All drawing uses only the top frame. Refuse before touching other state.
TR_OWNER:
        OR A
        JR Z,TR_DENY
        PUSH HL
        LD HL,TR_ID
        CP (HL)
        POP HL
        JR NZ,TR_DENY
        PUSH BC
        PUSH DE
        PUSH HL
        CALL T2_OPEN
        OR A
        JR NZ,TR_REFUSE
        LD DE,4
        ADD HL,DE
        LD A,(HL)
        CP 24
        JR NZ,TR_REFUSE
        INC HL
        LD A,(HL)
        CP 80
        JR NZ,TR_REFUSE
        INC HL
        LD A,(TR_FLAGS)
        CP (HL)
        JR NZ,TR_REFUSE
        CALL TR_QUERY
        LD HL,TR_GRAPH
        CP (HL)
        JR NZ,TR_REFUSE
        XOR A
        JR TR_RETURN
TR_REFUSE:
        LD A,1
        OR A
TR_RETURN:
        POP HL
        POP DE
        POP BC
        LD IX,(TR_FRAME)
        RET
; Only the Banked paired adapter can opt in. A query never prints.
TR_QUERY:
        LD HL,(T2_MCON+12)
        LD DE,0048H
        OR A
        SBC HL,DE
        JR NZ,TR_ASCII
        LD C,0
        CALL TR_GLYPH
        CP 0D7H
        RET Z
TR_ASCII:
        XOR A
        RET
TR_GLYPH:
        LD HL,(T2_MCON+12)
        LD A,128
        JP (HL)
TR_DENY: LD A,4
        OR A
        RET
TR_BIND:
        LD (TR_FRAME),IX
        LD A,(TR_SERIAL)
        INC A
        LD (TR_SERIAL),A
        LD (IX+4),A
        LD (TR_ID),A
        XOR A
        RET

; A=owner BC=absolute top,left DE=height,width. At most two modal layers.
TR_PUSH:
        CALL TR_OWNER
        RET NZ
        LD A,(TR_SERIAL)
        CP 255
        JP Z,TR_BUSY
        LD HL,(TR_FRAME)
        LD A,L
        CP TR_LAST & 255
        JP Z,TR_BUSY
        LD A,D
        DEC A
        CP 10
        JP NC,TR_BAD
        LD A,E
        DEC A
        CP 48
        JP NC,TR_BAD
        LD A,D
        ADD A,B
        JP C,TR_BAD
        CP 25
        JP NC,TR_BAD
        LD A,E
        ADD A,C
        JP C,TR_BAD
        CP 81
        JP NC,TR_BAD

        PUSH DE
        LD DE,7
        ADD IX,DE
        POP DE
        LD (IX+0),B
        LD (IX+1),C
        LD (IX+2),D
        LD (IX+3),E
        LD HL,(TR_CURSOR)
        LD (IX+5),L
        LD (IX+6),H
        LD (TR_CURSOR),BC
        CALL TR_BIND
        XOR A
        JR TR_RECT

TR_POP:
        CALL TR_OWNER
        RET NZ
        PUSH IX
        POP HL
        LD A,L
        CP TR_ROOT & 255
        JP Z,TR_BUSY
        LD L,(IX+5)
        LD H,(IX+6)
        LD (TR_CURSOR),HL
        LD A,1
        CALL TR_RECT
        OR A
        RET NZ
        LD DE,0FFF9H
        ADD IX,DE
        LD (TR_FRAME),IX
        LD A,(IX+4)
        LD (TR_ID),A
        XOR A
        RET

; Save and clear, or restore. Paint exactly the covered rectangle.
TR_RECT:
        LD (TR_RESTORE),A
        LD DE,TR_SAVE
        PUSH IX
        POP HL
        LD A,L
        CP TR_LAST & 255
        JR NZ,TR_FIRST
        INC D
        INC D
TR_FIRST:
        LD B,(IX+0)
        LD C,(IX+1)
        LD A,(IX+2)
        LD (TR_ROWS),A
TR_ROW:
        CALL TR_ADDR
        PUSH HL
        PUSH BC
        LD B,(IX+3)
        LD A,(TR_RESTORE)
        OR A
        JR NZ,TR_COPY
TR_SAVELOOP:
        LD A,(HL)
        LD (DE),A
        LD (HL),32
        INC DE
        INC HL
        DJNZ TR_SAVELOOP
        JR TR_PAINT
TR_COPY:
        LD A,(DE)
        LD (HL),A
        INC DE
        INC HL
        DJNZ TR_COPY
TR_PAINT:
        POP BC
        POP HL
        PUSH DE
        PUSH BC
        LD A,(IX+3)
        CALL TR_DRAW
        POP BC
        POP DE
        OR A
        JP NZ,TR_LOST
        INC B
        LD HL,TR_ROWS
        DEC (HL)
        JR NZ,TR_ROW
        JP TR_PLACE

; A=owner B,C=relative row,col DE=text L=count H=0 plain, 1 strong, 2 border.
; Clip on the right before reading input. Control and high bytes become '?'.
TR_WRITE:
        CALL TR_OWNER
        RET NZ
        LD A,B
        CP (IX+2)
        JP NC,TR_BAD
        LD A,C
        CP (IX+3)
        JP NC,TR_BAD
        LD A,H
        CP 3
        JP NC,TR_BAD
        LD A,L
        OR A
        RET Z
        LD A,(IX+3)
        SUB C
        CP L
        JR C,TR_CLIP
        LD A,L
TR_CLIP:
        LD (TR_COUNT),A
        LD A,H
        RRCA
        LD (TR_STYLE),A
        LD A,(IX+0)
        ADD A,B
        LD B,A
        LD A,(IX+1)
        ADD A,C
        LD C,A
        LD (TR_CURSOR),BC
        CALL TR_ADDR
        PUSH HL
        PUSH BC
        LD A,(TR_COUNT)
        LD B,A
TR_TEXT:
        LD A,(TR_STYLE)
        CP 1
        LD A,(DE)
        JR NZ,TR_PLAIN
        ; Only style 2 interprets these printable stroke tokens.
        PUSH HL
        LD HL,TR_MARKS
        LD C,1
TR_MATCH:
        CP (HL)
        JR Z,TR_FOUND
        INC HL
        INC C
        BIT 3,C
        JR Z,TR_MATCH
        CP (HL)
        JR Z,TR_FOUND
        LD C,A
        CP 32
        JR C,TR_REPLACE
        CP 127
        JR C,TR_FOUND
TR_REPLACE:
        LD C,'?'
TR_FOUND:
        POP HL
        LD A,C
        JR TR_STORE
TR_PLAIN:
        CP 32
        JR C,TR_SUB
        CP 127
        JR C,TR_PRINT
TR_SUB: LD A,'?'
TR_PRINT:
        LD C,A
        LD A,(TR_STYLE)
        OR C
TR_STORE:
        LD (HL),A
        INC DE
        INC HL
        DJNZ TR_TEXT
        POP BC
        POP HL
        LD A,(TR_COUNT)
        CALL TR_DRAW
        OR A
        JP NZ,TR_LOST
TR_PLACE:
        LD BC,(TR_CURSOR)
        LD A,2
        CALL T2_EMIT
        OR A
        JP NZ,TR_LOST
        RET

TR_ADDR:
        PUSH DE
        LD L,B
        LD H,0
        ADD HL,HL
        ADD HL,HL
        LD E,B
        LD D,0
        ADD HL,DE
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD E,C
        ADD HL,DE
        LD DE,TR_CELLS
        ADD HL,DE
        POP DE
        RET

; BC is the absolute start, HL the first cell, A the width.
TR_DRAW:
        PUSH HL
        PUSH AF
        LD A,2
        CALL T2_EMIT
        OR A
        JR Z,TR_READY
        POP AF
        POP HL
        LD A,1
        RET
TR_READY:
        XOR A
        LD (TR_ACTIVE),A
        POP AF
        POP HL
        LD B,A
TR_OUT:
        LD A,(TR_FLAGS)
        BIT 3,A
        JR Z,TR_BYTE
        LD A,(HL)
        AND 128
        LD C,A
        LD A,(TR_ACTIVE)
        CP C
        JR Z,TR_BYTE
        LD A,C
        LD (TR_ACTIVE),A
        OR A
        LD A,4
        JR NZ,TR_ATTR
        INC A
TR_ATTR:
        PUSH HL
        PUSH BC
        CALL T2_EMIT
        POP BC
        POP HL
        OR A
        RET NZ
TR_BYTE:
        PUSH BC
        PUSH HL
        LD A,(HL)
        AND 127
        CP 32
        JR NC,TR_CHAR
        LD C,A
        LD A,(TR_GRAPH)
        OR A
        JR Z,TR_FALLBACK
        CALL TR_GLYPH
        OR A
        JR Z,TR_NEXT
        POP HL
        POP BC
        RET
TR_FALLBACK:
        LD HL,TR_SUBST-1
        LD B,0
        ADD HL,BC
        LD A,(HL)
TR_CHAR:
        LD E,A
        LD C,2
        CALL 5
TR_NEXT:
        POP HL
        POP BC
        INC HL
        DJNZ TR_OUT
        LD A,(TR_ACTIVE)
        OR A
        RET Z
        LD A,5
        JP T2_EMIT

; Change the root drawing rectangle without erasing cells. Popups use screen coordinates.
TR_VIEW:
        CALL TR_OWNER
        RET NZ
        LD HL,(TR_FRAME)
        LD A,L
        CP TR_ROOT & 255
        JP NZ,TR_BUSY
        LD A,D
        OR A
        JP Z,TR_BAD
        ADD A,B
        JP C,TR_BAD
        CP 25
        JP NC,TR_BAD
        LD A,E
        OR A
        JP Z,TR_BAD
        ADD A,C
        JP C,TR_BAD
        CP 81
        JP NC,TR_BAD
        LD (IX+0),B
        LD (IX+1),C
        LD (IX+2),D
        LD (IX+3),E
        LD (TR_CURSOR),BC
        JP TR_PLACE

; Scroll only the active rectangle up by one line. Cursor stays in place.
TR_SCROLL:
        CALL TR_OWNER
        RET NZ
        LD B,(IX+0)
        LD C,(IX+1)
        LD A,(IX+2)
        LD (TR_ROWS),A
TR_SHIFT:
        CALL TR_ADDR
        PUSH HL
        PUSH BC
        LD A,(TR_ROWS)
        DEC A
        JR Z,TR_BLANK
        PUSH HL
        LD DE,80
        ADD HL,DE
        POP DE
        LD B,0
        LD C,(IX+3)
        LDIR
        JR TR_LINE
TR_BLANK:
        LD B,(IX+3)
TR_SPACE:
        LD (HL),32
        INC HL
        DJNZ TR_SPACE
TR_LINE:
        POP BC
        POP HL
        PUSH BC
        LD A,(IX+3)
        CALL TR_DRAW
        POP BC
        OR A
        JP NZ,TR_LOST
        INC B
        LD HL,TR_ROWS
        DEC (HL)
        JR NZ,TR_SHIFT
        JP TR_PLACE

TR_END:
        LD A,(TR_ID)
        CALL TR_OWNER
        JP NZ,TR_LOST
        XOR A
        LD (TR_ID),A
        LD A,7
        JP T2_EMIT

TR_MARKS: DB '-|{}<>^~'
TR_SUBST: DB '-|++++++'
TR_GRAPH: DB 0
TR_FLAGS: DB 0
TR_ID: DB 0
TR_SERIAL: DB 0
TR_COUNT: DB 0
TR_ROWS: DB 0
TR_STYLE: DB 0
TR_ACTIVE: DB 0
TR_RESTORE: DB 0
TR_FRAME: DW 0
TR_CURSOR: DW 0
TR_ROOT: DB 0,0,24,80,0,0,0
        DS 7,0
TR_LAST: DS 7,0
TR_CELLS: DS 1920,0
TR_SAVE: DS 1024,0
TR_LIMIT:
