; Standard /LOGICAL syntax with a catalogue ID. All syntax and trailing
; data are checked before a single atomic BIOS request.
; @assignment-ui@
CFALIAS:
        LD DE,LISTOPT
        CALL WORD
        JP NZ,TRYLOG
        CALL SPACES
        JP NZ,USAGE
        LD DE,IDS
        JP DONE
LISTOPT: DB '/FORMATS',0
IDS:
        INCLUDE alias-ids.inc
TRYLOG: LD DE,LOPT
        CALL PREFIXEQ
        JP NZ,CFOPTIONS
LETTERIN:
        CALL NEXTARG
        SUB 'A'
        CP 16
        JP NC,USAGE
        LD (REQ),A
        CALL BLANK
        LD A,(INTERACT)
        OR A
        JR NZ,UNITIN
        LD DE,UOPT
        CALL PREFIXEQ
        JP NZ,USAGE
UNITIN: CALL DIGITIN
        LD (REQ+1),A
        LD A,B
        OR A
        JP Z,USAGE
        LD A,(HL)
        CP ' '
        JR Z,ONEUNIT
        LD A,(REQ+1)
        DEC A
        JP NZ,USAGE
        CALL DIGITIN
        CP 6
        JP NC,USAGE
        ADD A,10
        LD (REQ+1),A
ONEUNIT:
        CALL BLANK
        LD A,(INTERACT)
        OR A
        JR NZ,FORMATIN
        LD DE,FOPT
        CALL PREFIXEQ
        JP NZ,USAGE
FORMATIN:
        CALL NEXTARG
        CP '"'
        PUSH AF
        JR Z,QUOTED
        DEC HL
        INC B
QUOTED: LD DE,REQ+2
        LD C,6
GETID:  CALL NEXTARG
        LD (DE),A
        INC DE
        DEC C
        JR NZ,GETID
        POP AF
        JR NZ,UNQUOTED
        CALL NEXTARG
        CP '"'
        JP NZ,USAGE
UNQUOTED:
        CALL SPACES
        JP NZ,USAGE
VAPPLY: LD DE,REQ
        LD BC,043B5H               ; validate before requesting a change
        CALL 5
        OR A
        JP NZ,BINDERROR
        LD DE,REQ
        LD BC,04B5H
        CALL 5
        OR A
        JP NZ,BINDERROR
        LD DE,APPLIEDMSG
        JP DONE
PREFIXEQ:
        PUSH BC
        PUSH HL
PFX:    LD A,(DE)
        OR A
        JP Z,MATCHED
        LD A,B
        OR A
        JP Z,NOMATCH
        LD A,(DE)
        CP (HL)
        JP NZ,NOMATCH
        INC DE
        INC HL
        DEC B
        JR PFX
BLANK:  CALL NEXTARG
        CP ' '
        JP NZ,USAGE
        JP SPACES
DIGITIN:
        CALL NEXTARG
        SUB '0'
        CP 10
        JP NC,USAGE
        RET
NEXTARG:
        LD A,B
        OR A
        JP Z,USAGE
        LD A,(HL)
        INC HL
        DEC B
        RET
LOPT:   DB '/LOGICAL=',0
UOPT:   DB '/PHYSICAL=',0
FOPT:   DB '/FORMAT=',0
BINDERROR:
        LD DE,REJECTED
        JP DONE
REJECTED: DB 'Drive or format unavailable. Nothing changed.',13,10,'$'
APPLIEDMSG: DB 'Drive changed until cold boot. CONFIG /SAVE to retain.',13,10,'$'
