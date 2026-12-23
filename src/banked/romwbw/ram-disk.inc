; One physical memory disk, independent of letter and device number.
; RAMCAT is generated from the same FDF as the guest catalogue. This
; immutable limit prevents a replaced FDB or saved row from mapping past MD0.
RAMCAT  EQU 02F80H
ROMOK:  DB 0
        IF COMBO EQ 0
ROMCAT  EQU 0
        ENDIF
RAMOK:  DB 0
RAMPROBE:
        ; RCZ80_std uses disk unit 0 for MD0. Require memory disk zero,
        ; RAM attribute, 512 sectors of 512 bytes. Never write to MD1 (ROM).
        LD BC,01700H
        CALL 0FFF0H
        OR D
        OR E
        RET NZ
        LD A,C
        CP 015H
        RET NZ
        LD BC,01A00H
        CALL 0FFF0H
        OR D
        OR E
        OR L
        OR C
        RET NZ
        LD A,H
        CP 2
        RET NZ
        CP B
        RET NZ
        LD A,1
        LD (RAMOK),A
        RET

; Only inspect MD0 on first committed use. Cold RAM on RC2014 contains
; random bytes. Keep valid directories, refuse isolated damage, and
; initialize only uniform blank or overwhelmingly invalid directories.
RAMINIT:LD A,(RAMOK)
        CP 2
        RET Z
        LD HL,0
        LD (RAMSEC),HL
        LD (RAMBAD),HL
        LD A,1
        LD (BLANK),A
RAMSCAN:LD B,013H
        CALL RAMIO
        RET NZ
        LD HL,07900H
        LD A,(RAMSEC)
        OR A
        JR NZ,RAMTEST
        LD A,(HL)
        LD (RAMFILL),A
        OR A
        JR Z,RAMTEST
        CP 255
        JR NZ,MIXED
RAMTEST:LD A,(RAMFILL)
        LD BC,512
RAMBYTE:CPI
        JR NZ,MIXED
        JP PE,RAMBYTE
        JR USERS
MIXED:  XOR A
        LD (BLANK),A
USERS:  LD HL,07900H
        LD DE,32
        LD B,16
RAMUSER:LD A,(HL)
        CP 0E5H
        JR Z,USEROK
        CP 34                   ; user areas, label, CP/M 3 timestamp
        JR C,USEROK
        PUSH HL
        LD HL,(RAMBAD)
        INC HL
        LD (RAMBAD),HL
        POP HL
USEROK: ADD HL,DE
        DJNZ RAMUSER
        CALL RAMNEXT
        JR NZ,RAMSCAN
        LD A,(BLANK)
        OR A
        JR NZ,NEWMD
        LD HL,(RAMBAD)
        LD A,H
        OR L
        JR Z,RAMREADY
        LD DE,192
        SBC HL,DE
        JR NC,NEWMD
        OR 1
        RET
NEWMD:  LD HL,07900H
        LD DE,07901H
        LD BC,511
        LD (HL),0E5H
        LDIR
        XOR A
        LD (RAMSEC),A
RAMCLEAR:
        LD B,014H
        CALL RAMIO
        RET NZ
        CALL RAMNEXT
        JR NZ,RAMCLEAR
RAMREADY:
        LD A,2
        LD (RAMOK),A
        XOR A
        RET
RAMNEXT:LD HL,RAMSEC
        INC (HL)
        LD A,(HL)
        CP 16
        RET
RAMBAD: DW 0
BLANK:  DB 0
RAMSEC: DW 0
RAMFILL:DB 0
RAMIO:  PUSH BC
        LD HL,(RAMSEC)
        LD DE,08000H
        LD BC,01200H
        CALL 0FFF0H
        POP BC
        OR A
        RET NZ
        LD C,0
        LD A,(USER+1)
        LD D,A
        LD E,1
        LD HL,07900H
        CALL 0FFF0H
        OR A
        RET
; End RAM backend

; Same convention as UNIQUE. Check before any assignment is removed.
RAMUNIQ:CP 4
        LD A,(RAMOK)
        JR NZ,MDUNIQ
        LD A,(ROMOK)
MDUNIQ:
        OR A
        JP Z,BADSL
        LD HL,STATE
        LD DE,128
        XOR A
RAMLOOP:CP C
        JR Z,RAMSKIP
        PUSH AF
        LD A,(INFO)
        CP (HL)
        JR Z,RAMDUP
        POP AF
RAMSKIP:ADD HL,DE
        INC A
        CP 16
        JR NZ,RAMLOOP
        RET

RAMDUP: POP AF
        POP HL
        JP ALIAS

; Both /SET and the editor reach this point only after validation.
RAMOPEN:
        ; ROM never goes through the RAM directory initializer.
        LD A,H
        CP ROMCAT/256
        JR NZ,MDINIT
        LD A,L
        CP ROMCAT AND 255
        RET Z
MDINIT: PUSH BC
        PUSH HL
        PUSH IX
        PUSH IY
        CALL RAMINIT
        POP IY
        POP IX
        POP HL
        POP BC
        RET Z
        JP BADSL

; The mapper supplies a checked track and biased sector within the track.
; Bound both again before returning a firmware LBA, including direct calls.
ROMADDR:LD BC,03001H           ; 48 tracks, unit 1
        JR MDADDR
RAMADDR:LD BC,02000H
MDADDR: LD HL,(VTRACK)
        LD A,H
        OR A
        JP NZ,FAIL
        LD A,L
        CP B
        JP NC,FAIL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,(PARAM)
        DEC D
        JP NZ,FAIL
        LD A,E
        CP 16
        JP NC,FAIL
        ADD HL,DE
        LD DE,0
        LD A,C
        OR A
        RET Z
        LD B,C
        LD C,5
        RET
