; SHLL 1.0 cooperative transient interface. Include once after program code.
; SHOPEN returns carry on refusal, Z on first launch, NZ after a claim.
SHLOOK: LD DE,SHREQ
        LD C,182
        CALL 5
        OR A
        JR NZ,SHERR
        LD (SHCALL+1),HL
        RET
SHGET:  PUSH BC
        PUSH DE
        PUSH HL
        LD E,A
SHCALL: CALL 0
        OR A
        LD A,L
        POP HL
        POP DE
        POP BC
        SCF
        RET NZ
        OR A
        RET
SHERR:  SCF
        RET
SHDO:   CALL SHGET
        RET C
        OR A
        RET Z
        SCF
        RET
SHOPEN: CALL SHLOOK
        RET C
        XOR A
        CALL SHGET
        RET C
        CP 5
        JR Z,SHCLAIM
        OR A
        JR NZ,SHERR
SHREGISTER: LD A,128
        CALL SHDO
        RET C
        XOR A
        JR SHCOPY
SHCLAIM: LD A,129
        CALL SHDO
        RET C
        LD A,1
SHCOPY: LD (SHBACK),A
        LD HL,SHSTATE
        LD B,26
        LD A,11
SHREAD: PUSH AF
        CALL SHGET
        JP C,SHDROP
        LD (HL),A
        INC HL
        POP AF
        INC A
        DJNZ SHREAD
        LD HL,SHTOKEN
        LD B,3
        LD A,139
SHTAKE: PUSH AF
        CALL SHGET
        JP C,SHDROP
        LD (HL),A
        INC HL
        POP AF
        INC A
        DJNZ SHTAKE
        LD A,127
        CALL SHGET
        RET C
        LD (HL),A
        LD A,(SHBACK)
        OR A
        RET
SHCHECK: LD HL,SHTOKEN
        LD B,3
        LD C,139
SHCMP:  LD A,C
        CALL SHGET
        RET C
        CP (HL)
        JR NZ,SHERR
        INC HL
        INC C
        DJNZ SHCMP
        LD A,127
        CALL SHGET
        RET C
        CP (HL)
        JR NZ,SHERR
        RET
SHSAVE: CALL SHCHECK
        RET C
        LD HL,SHSTATE
        LD B,26
SHLOOP: LD A,(HL)
        RRCA
        RRCA
        RRCA
        RRCA
        CALL SHNIB
        RET C
        LD A,(HL)
        CALL SHNIB
        RET C
        INC HL
        DJNZ SHLOOP
        RET
SHNIB:  AND 15
        ADD A,144
        JP SHDO
; HL -> length and 1..125 printable ASCII bytes. Validate before staging.
SHRUN:  LD A,(HL)
        DEC A
        CP 125
        JR NC,SHBAD
        PUSH HL
        LD B,(HL)
SHVALID: INC HL
        LD A,(HL)
        SUB 32
        CP 95
        JR NC,SHDROP
        DJNZ SHVALID
        CALL SHSAVE
        POP HL
        RET C
        LD B,(HL)
SHWRITE: INC HL
        LD A,(HL)
        OR 128
        CALL SHDO
        RET C
        DJNZ SHWRITE
        LD A,130
        JR SHEND
SHDROP: POP HL
SHBAD:  SCF
        RET
SHPAUSE: CALL SHSAVE
        RET C
        LD A,132
        JR SHEND
SHEXIT: CALL SHCHECK
        RET C
        LD A,131
SHEND:  CALL SHDO
        RET C
        JP 0
SHREQ:  DB 1,20,0,0,'SHLL',1,0
        DS 10,0
SHBACK: DB 0
SHTOKEN: DS 3,0
SHDEPTH: DB 0
SHSTATE: DS 26,0
