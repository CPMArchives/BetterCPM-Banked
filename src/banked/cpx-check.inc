; Preflight the named addition in the transient's own memory, using
; exactly the warm loader's allocation and carrier checks. No callbacks.
CHECKLOAD:
        LD A,(REQUEST+1)
        CP 1
        RET NZ
        LD E,255
        CALL USER
        PUSH AF
        LD E,0
        CALL USER
        LD HL,TOP
        LD (CRBOUND),HL
        LD HL,CRCPXMAG
        LD (CRMAGPTR),HL
        XOR A
        LD (QUERY+2),A
SCANCPX:
        LD DE,QUERY
        LD C,176
        CALL 5
        OR A
        JR Z,CANDIDATE
        CP 1
        JR NZ,DECLINE
        LD HL,QUERY+4
        LD DE,REQUEST+4
        LD B,8
SAME:   LD A,(DE)
        CP (HL)
        JR NZ,OTHER
        INC HL
        INC DE
        DJNZ SAME
        JR ACCEPT
OTHER:  LD HL,QUERY+4
        CALL CHECKONE
        LD HL,QUERY+2
        INC (HL)
        JR SCANCPX
CANDIDATE:
        LD HL,REQUEST+4
        CALL CHECKONE
        JR NZ,DECLINE
ACCEPT: POP AF
        LD E,A
        JP USER
DECLINE:
        POP AF
        LD E,A
        CALL USER
        LD DE,REJECT
        CALL PRINT
        JP DONE
CHECKONE:
        LD DE,FCB+1
        LD BC,8
        LDIR
        LD HL,FCB+12
        LD B,24
CZERO:  LD (HL),0
        INC HL
        DJNZ CZERO
        LD DE,FCB
        LD C,15
        CALL 5
        INC A
        JP NZ,CRLOAD
        OR 1
        RET
QUERY:  DB 1,0,0,0,'        '
REJECT: DB 'CPX unavailable, invalid or too large',13,10,'$'
