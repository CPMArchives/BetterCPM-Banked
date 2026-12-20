LFILL:  LD A,(LDLETTER)
        LD (REQ),A
        CALL FETCH
        LD A,(REQ+1)
        CP 16
        JP NC,LDHOLE
        LD (LDUNIT),A
        LD A,(REQ+68)
        DEC A
        CP 255
        JR NZ,LFID
        DEC A
LFID:   LD (LDFMT),A
        RET
LROWINFO:
        LD A,(LDUNIT)
        CP 16
        LD HL,LDUNSET
        JP NC,PUTS
        LD A,(LDFMT)
LPRINT: CP 254
        JP NZ,LDPRINT
LFACT:  LD A,(LDLETTER)
        LD (REQ),A
        CALL FETCH
        CALL DETECT
        JP PRINT
; cpmsim admits every profile in the installed selector table.
LFILTER:LD HL,LDVEC
        XOR A
LFNEXT: LD (HL),A
        INC HL
        INC A
        CP LDPROFILES
        JR C,LFNEXT
        LD (LDTOTAL),A
        RET
LSAVE:  LD A,(LDLETTER)
        LD (REQ),A
        LD A,(LDREMOVE)
        OR A
        JR Z,LFWRITE
        LD C,25
        CALL 5
        LD HL,LDLETTER
        CP (HL)
        JP Z,BINDERROR
        LD A,255
        LD (REQ+1),A
        JP VAPPLY
LFWRITE:LD A,(LDUNIT)
        CP 16
        JP NC,LDBAD
        LD (REQ+1),A
        LD A,(LDFMT)
        CP LDPROFILES
        JP NC,LDBAD
        CALL LDPOINTER
        LD DE,REQ+2
        LD BC,6
        LDIR
        JP VAPPLY
