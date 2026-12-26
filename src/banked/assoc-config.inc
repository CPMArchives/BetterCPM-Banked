; WORD matched /ASSOC. Convert the bounded remainder to a local ASCIIZ tail.
AS_CONFIG:
        LD E,B
        LD D,0
        PUSH HL
        ADD HL,DE
        LD (HL),0
        POP HL
AS_BEGIN:  PUSH HL
        CALL AS_INIT
        POP HL
        CALL AS_SKIP
        JP Z,AS_LIST
        LD DE,AS_ENTRY+1
        LD B,3
        CALL AS_TOKEN
        CALL AS_SKIP
        JP Z,AS_INVALID
        LD A,(HL)
        INC HL
        LD (AS_ENTRY),A
        CP '-'
        JR Z,AS_SHORT
        CP '0'
        JR Z,AS_SHORT
        CP '1'
        JR Z,AS_SHORT
        CP 'C'
        JR Z,AS_NAME
        CP 'B'
        JR Z,AS_NAME
        CP 'S'
        JP NZ,AS_INVALID
AS_NAME:   CALL AS_SKIP
        JP Z,AS_INVALID
        LD DE,AS_ENTRY+4
        LD B,8
        CALL AS_TOKEN
AS_SHORT:  CALL AS_SKIP
        JP NZ,AS_INVALID
        LD HL,AS_COM
        CALL AS_SAME
        JP Z,AS_INVALID
        LD IX,AS_MAP
        LD HL,AS_ZEX
        CALL AS_SAME
        JR Z,AS_FOUND
        LD IX,AS_MAP+14
        LD HL,AS_SUBM
        CALL AS_SAME
        JR Z,AS_FOUND
        LD A,(AS_ENTRY)
        CP 'S'
        JP Z,AS_INVALID
        LD IX,AS_MAP+28
        LD B,7
AS_SCAN:   LD A,(IX+0)
        OR A
        JR NZ,AS_CMP
        LD (AS_FREE),IX
AS_CMP:    PUSH IX
        POP HL
        INC HL
        CALL AS_SAME
        JR Z,AS_FOUND
        LD DE,14
        ADD IX,DE
        DJNZ AS_SCAN
        LD IX,(AS_FREE)
        PUSH IX
        POP HL
        LD A,H
        OR L
        JP Z,AS_INVALID
AS_FOUND:  PUSH IX
        POP DE
        LD A,(AS_ENTRY)
        CP '-'
        JR Z,AS_ERASE
        CP '0'
        JR Z,AS_TOGGLE
        CP '1'
        JR Z,AS_TOGGLE
        LD HL,AS_ENTRY
        LD BC,14
        LDIR
        JR AS_SAVE
AS_ERASE:  LD B,14
        XOR A
AS_ZERO:   LD (DE),A
        INC DE
        DJNZ AS_ZERO
        JR AS_SAVE
AS_TOGGLE: LD (IX+12),A
        LD A,(IX+0)
        OR A
        JP Z,AS_INVALID
AS_SAVE:   CALL AS_SUM
        LD (AS_SEAL),DE
        LD DE,AS_BAK
        LD C,15
        CALL 5
        INC A
        JP NZ,AS_BADCFG
        LD DE,AS_TMP
        LD C,15
        CALL 5
        INC A
        JP NZ,AS_BADCFG
        LD DE,AS_TMP
        LD C,22
        CALL AS_IO
        LD DE,AS_TMP
        LD C,21
        CALL 5
        OR A
        JP NZ,AS_BADCFG
        LD DE,AS_TMP
        LD C,16
        CALL AS_IO
        LD A,(AS_EXISTS)
        OR A
        JR Z,AS_PUBLISH
        LD DE,AS_OLD
        LD C,23
        CALL AS_IO
AS_PUBLISH:LD DE,AS_NEW
        LD C,23
        CALL 5
        INC A
        JR NZ,AS_OK
        LD DE,AS_UNDO
        LD C,23
        CALL 5
        JP AS_BADCFG
AS_OK:     LD A,(AS_EXISTS)
        OR A
        JR Z,AS_SAVED
        LD DE,AS_BAK
        LD C,19
        CALL AS_IO
AS_SAVED:  LD DE,AS_MSG
        JP AS_REPORT
AS_IO:     CALL 5
        INC A
        JP Z,AS_BADCFG
        RET
AS_LIST:   LD IX,AS_MAP
        LD B,9
AS_SHOW:   LD A,(IX+0)
        OR A
        JR Z,AS_NEXT
        PUSH BC
        PUSH IX
        POP HL
        LD B,13
AS_PUT:    LD E,(HL)
        PUSH HL
        PUSH BC
        LD C,2
        CALL 5
        POP BC
        POP HL
        INC HL
        DJNZ AS_PUT
        LD DE,AS_NL
        LD C,9
        CALL 5
        POP BC
AS_NEXT:   LD DE,14
        ADD IX,DE
        DJNZ AS_SHOW
        LD DE,AS_DONE
        JP AS_REPORT
AS_SAME:   LD DE,AS_ENTRY+1
        LD A,(DE)
        CP (HL)
        RET NZ
        INC DE
        INC HL
        LD A,(DE)
        CP (HL)
        RET NZ
        INC DE
        INC HL
        LD A,(DE)
        CP (HL)
        RET
AS_TOKEN:  LD A,(HL)
        OR A
        RET Z
        CP ' '
        RET Z
        CP '0'
        JR C,AS_INVALID
        CP '9'+1
        JR C,AS_GOOD
        CP 'A'
        JR C,AS_INVALID
        CP 'Z'+1
        JR NC,AS_INVALID
AS_GOOD:   LD (DE),A
        INC DE
        INC HL
        DJNZ AS_TOKEN
        LD A,(HL)
        OR A
        RET Z
        CP ' '
        RET Z
AS_INVALID:LD DE,AS_USAGE
        JP AS_REPORT
AS_SKIP:   LD A,(HL)
        CP ' '
        JR NZ,AS_ENDSP
        INC HL
        JR AS_SKIP
AS_ENDSP:  OR A
        RET
AS_COM:    DB 'COM'
AS_ZEX:    DB 'ZEX'
AS_SUBM:   DB 'SUB'
AS_ENTRY:  DB '            1',0
AS_FREE:   DW 0
AS_NL:     DB 13,10,'$'
AS_MSG:    DB 'Association saved',13,10,'$'
AS_DONE:   DB 'End associations',13,10,'$'
AS_USAGE:  DB 'CONFIG /ASSOC ext B|C|S handler or ext 0|1|-',13,10,'$'
AS_TMP:    DB 1,'ASSOC   NEW'
        DS 24,0
AS_BAK:    DB 1,'ASSOC   BAK'
        DS 24,0
AS_OLD:    DB 1,'ASSOC   CFG',0,0,0,0,1,'ASSOC   BAK'
        DS 8,0
AS_NEW:    DB 1,'ASSOC   NEW',0,0,0,0,1,'ASSOC   CFG'
        DS 8,0
AS_UNDO:   DB 1,'ASSOC   BAK',0,0,0,0,1,'ASSOC   CFG'
        DS 8,0

        INCLUDE assoc-reg.inc
