; STAT only. Strip one standalone /PAUSE from the folded command tail.
; Compact whitespace as the normal parser expects exact keyword lengths.
PGPARSE:LD HL,TAIL+1
        LD DE,TAIL+1
        LD A,(TAIL)
        LD B,A
PGNEXT: CALL PGSKIP
        JR Z,PGEND
        PUSH HL
        PUSH BC
        LD C,0
PGWORD: INC C
        INC HL
        DEC B
        JR Z,PGTEST
        LD A,(HL)
        CP ' '
        JR Z,PGTEST
        CP 9
        JR NZ,PGWORD
PGTEST: LD A,C
        CP 6
        JR NZ,PGKEEP
        LD A,(PGEN)
        OR A
        JR NZ,PGKEEP
        PUSH DE
        PUSH HL
        LD DE,PGOPT+5
        LD C,6
PGCMP:  DEC HL
        LD A,(DE)
        CP (HL)
        JR NZ,PGMISS
        DEC DE
        DEC C
        JR NZ,PGCMP
        POP HL
        POP DE
        POP AF
        POP AF
        LD A,1
        LD (PGEN),A
        JR PGNEXT
PGMISS: POP HL
        POP DE
PGKEEP: POP BC
        POP HL
        LD A,E
        CP 81H
        JR Z,PGCOPY
        LD A,' '
        LD (DE),A
        INC DE
PGCOPY: LD A,(HL)
        CP ' '
        JR Z,PGNEXT
        CP 9
        JR Z,PGNEXT
        LD (DE),A
        INC DE
        INC HL
        DJNZ PGCOPY
PGEND:  LD A,E
        SUB 81H
        LD (TAIL),A
        RET
PGSKIP: LD A,B
        OR A
        RET Z
        LD A,(HL)
        CP ' '
        JR Z,PGADV
        CP 9
        RET NZ
PGADV:  INC HL
        DEC B
        JR PGSKIP
PGOPT:  DB '/PAUSE'
PGEN:   DB 0
PGROWS: DB 0
PGCOL:  DB 0
PGMSG:  DB '-- More --  Space continues, Q quits$'
PGERASE:DB 13,'                                    ',13,'$'
PGTEXT: PUSH HL
        PUSH BC
        PUSH DE
        EX DE,HL
PGLOOP: LD A,(HL)
        CP '$'
        JR Z,PGOUT
        CALL PCHAR
        INC HL
        JR PGLOOP
PGOUT:  POP DE
        POP BC
        POP HL
        RET
; Count visible rows. Wait for the next character before asking for a key
; so that a report ending on a page boundary returns without a prompt.
PGCHAR: PUSH AF
        LD A,(PGROWS)
        CP 21
        JR C,PGDRAW
        LD DE,PGMSG
        LD C,9
        CALL BDOS
        LD C,1
        CALL BDOS
        PUSH AF
        LD DE,PGERASE
        LD C,9
        CALL BDOS
        POP AF
        CP 3
        JP Z,FINISH
        AND 0DFH
        CP 'Q'
        JP Z,FINISH
        XOR A
        LD (PGROWS),A
PGDRAW: POP AF
        LD E,A
        CP 13
        JR Z,PGRESET
        CP 10
        JR Z,PGROW
        CP 9
        JR Z,PGTAB
        CP 32
        JR C,PGSEND
        LD A,(PGCOL)
        INC A
        JR PGCHECK
PGTAB:  LD A,(PGCOL)
        AND 0F8H
        ADD A,8
PGCHECK:CP 80
        JR C,PGSTORE
PGROW:  LD HL,PGROWS
        INC (HL)
PGRESET:XOR A
PGSTORE:LD (PGCOL),A
PGSEND: LD C,2
        JP BDOS
