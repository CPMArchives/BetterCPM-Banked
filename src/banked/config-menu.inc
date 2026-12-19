FDSIZE EQU 21376
; MAIN, its key dispatch, labels and console procedures come from Standard.
; The Banked BIOS supplies logical bindings and saved selectors instead of
; Standard's mutable physical profiles and protected system tracks.
CFHEAD: DB 'CONFIG 1.0.2 (Banked)',0
CFMENU: LD A,1
        LD (INTERACT),A
        LD SP,4000H
        JP MAIN
CFRETURN:
        LD A,(INTERACT)
        OR A
        JP Z,0
        LD SP,4000H
        CALL PAUSE
CFBACK: LD SP,4000H
        XOR A
        LD (REQ),A
        JP MAIN
PHYSMENU:
        CALL UI_CLEAR
        JP SHOW
LOGMENU:
        CALL UI_CLEAR
        JP MEDIA

; Use the Standard FDB workbench to create or edit catalogue entries.
; Read the released COM from G0 into a bounded staging area. Switch back
; to the original user before running it and never execute a partial load.
EDITDRIVE:
        LD E,0
        CALL CFUSER
        LD DE,FDFCB
        LD C,15
        CALL 5
        CP 4
        JP NC,FDFAIL
        LD HL,8000H
FDNEXT: PUSH HL
        EX DE,HL
        LD C,26
        CALL 5
        LD DE,FDFCB
        LD C,20
        CALL 5
        POP HL
        CP 1
        JR Z,FDEOF
        OR A
        JR NZ,FDFAIL
        LD DE,128
        ADD HL,DE
        LD A,H
        CP 0E0H
        JR C,FDNEXT
        JR FDFAIL
FDEOF:  LD DE,8000H
        OR A
        SBC HL,DE
        LD DE,FDSIZE
        OR A
        SBC HL,DE
        JR NZ,FDFAIL
        CALL CFREST
        XOR A
        LD (80H),A
        LD HL,5CH
        LD (HL),A
        INC HL
        LD B,11
FDFILL: LD (HL),' '
        INC HL
        DJNZ FDFILL
        LD HL,FDJUMP
        LD DE,0E000H
        LD BC,FDEND-FDJUMP
        LDIR
        JP 0E000H
FDJUMP: LD HL,8000H
        LD DE,100H
        LD BC,FDSIZE
        LDIR
        LD SP,0E000H
        LD HL,0
        PUSH HL
        JP 100H
FDEND:
FDFAIL: CALL CFREST
        LD DE,FDMISS
        JP DONE
FDFCB:  DB 7,'FDB     COM'
        DS 24,0
FDMISS: DB 'Cannot read G0:FDB.COM. Check the utility disk.',13,10,'$'

; Prompt templates and drive maps retain the validated Banked writers.
PD_MENU:LD HL,FHEAD
        CALL HEADER
        LD HL,FMSG
        CALL INPUT
        CP 64
        JP NC,USAGE
        LD B,A
        PUSH BC
        CALL CONFIRM
        POP BC
        LD HL,INBUF+2
        JP PSAVE
SAVEMENU:
        LD A,(DIRTY)
        OR A
        JP NZ,STWRITE
        LD HL,SHEAD
        CALL HEADER
        LD HL,SMSG
        CALL INPUT
        OR A
        JP Z,CFBACK
        PUSH AF
        CALL CONFIRM
        POP AF
        LD B,A
        LD HL,INBUF+2
        PUSH HL
        PUSH BC
MAPUP:  LD A,(HL)
        CP 'a'
        JR C,MAPNEXT
        CP 'q'
        JR NC,MAPNEXT
        SUB 32
        LD (HL),A
MAPNEXT:INC HL
        DJNZ MAPUP
        POP BC
        POP HL
        JP MAPSAVE
INPUT:  CALL PUTS
        LD DE,INBUF
        LD C,10
        CALL 5
        CALL CRLF
        LD A,(INBUF+1)
        RET
CONFIRM:LD HL,VERIFYQ
        CALL PUTS
        CALL KEY
        CP 'Y'
        JP NZ,CFBACK
        JP CRLF
FHEAD:  DB 'Command environment / PDS',0
FMSG:   DB 'Prompt (up to 63 characters, empty restores the default): ',0
SHEAD:  DB 'Save drive assignments for cold boot',0
SMSG:   DB 'Enter assignments such as C=14 O=2. Empty cancels.',13,10,0
VERIFYQ:DB 'Save for cold boot? [Y/N] ',0
INBUF:  DB 100,0
        DS 102,0
INTERACT: DB 0
DIRTY:  DB 0

; Banked boots B31:STARTUP.SUB. Preserve its PATH and the other setting.
; Refuse custom scripts, longer files and missing files. Never install
; Standard system sectors. B0:DEV selects one of the installed list routes.
STARTMENU:
        CALL STREAD
        LD HL,ATITLE
        CALL HEADER
        LD HL,APRE
        CALL PUTS
        LD HL,CMD
        CALL PUTS
        CALL CRLF
        LD HL,AMSG
        CALL PUTS
        CALL CHOICE
        CP 'C'
        JR Z,STCLEAR
        CP 'E'
        JP NZ,CFBACK
        LD HL,AEDIT
        CALL INPUT
        OR A
        JP Z,CFBACK
        CP 65
        JP NC,USAGE
        LD HL,INBUF+2
        CALL STSET
        JP CFBACK
STCLEAR:XOR A
        LD (CMD),A
        JP CHANGED
IO_MENU:CALL STREAD
        LD HL,BTITLE
        CALL HEADER
        LD HL,BMSG
        CALL PUTS
        LD HL,ROUTE
        CALL PUTS
        CALL CRLF
        LD HL,BCHOICE
        CALL PUTS
        CALL CHOICE
        LD HL,CRT
        CP 'A'
        JR Z,IOSET
        LD HL,SER
        CP 'B'
        JR Z,IOSET
        LD HL,NUL
        CP 'C'
        JP NZ,CFBACK
IOSET:  LD DE,ROUTE
        LD BC,3
        LDIR
CHANGED:LD A,1
        LD (DIRTY),A
        LD HL,PENDING
        CALL PUTS
        JP CFRETURN
STSET:  LD B,A
        LD DE,CMD
        OR A
        JR Z,STTER
STCOPY: LD A,(HL)
        CP 32
        JP C,USAGE
        CP 127
        JP NC,USAGE
        LD (DE),A
        INC HL
        INC DE
        DJNZ STCOPY
STTER:  XOR A
        LD (DE),A
        INC A
        LD (DIRTY),A
        RET
CFUSER: PUSH DE
        LD E,255
        LD C,32
        CALL 5
        LD (OLDUSER),A
        POP DE
        LD C,32
        JP 5
CFREST: LD DE,80H
        LD C,26
        CALL 5
        LD A,(OLDUSER)
        LD E,A
        LD C,32
        JP 5
STREAD: LD A,(LOADED)
        OR A
        RET NZ
        LD E,31
        CALL CFUSER
        LD DE,STFCB
        LD C,15
        CALL 5
        CP 4
        JP NC,STBAD
        LD DE,RECORD
        LD C,26
        CALL 5
        LD DE,STFCB
        LD C,20
        CALL 5
        OR A
        JP NZ,STBAD
        LD DE,SECOND
        LD C,26
        CALL 5
        LD DE,STFCB
        LD C,20
        CALL 5
        CP 1
        JP NZ,STBAD
        LD HL,RECORD
        LD DE,STPATH
        LD B,PATHLEN
        CALL SAME
        JP NZ,STBAD
        PUSH HL
        LD DE,DEVLINE
        LD B,DEVLEN
        CALL SAME
        JR NZ,NOTDEV
        POP DE
        PUSH HL
        LD DE,CRT
        LD B,3
        CALL SAME
        POP HL
        JR Z,VALIDRT
        PUSH HL
        LD DE,SER
        LD B,3
        CALL SAME
        POP HL
        JR Z,VALIDRT
        PUSH HL
        LD DE,NUL
        LD B,3
        CALL SAME
        POP HL
        JP NZ,STBAD
VALIDRT:LD DE,ROUTE
        LD BC,3
        LDIR
        LD A,(HL)
        CP 13
        JP NZ,STBAD
        INC HL
        LD A,(HL)
        CP 10
        JP NZ,STBAD
        INC HL
        JR STCMD
NOTDEV: POP HL
STCMD:  LD DE,CMD
        LD B,65
STSCAN: LD A,(HL)
        CP 1AH
        JR Z,STPAD
        CP 13
        JR Z,STNL
        CP 32
        JR C,STBAD
        CP 127
        JR NC,STBAD
        LD (DE),A
        INC HL
        INC DE
        DJNZ STSCAN
        JR STBAD
STNL:   INC HL
        LD A,(HL)
        CP 10
        JR NZ,STBAD
        INC HL
STPAD:  LD A,(HL)
        CP 1AH
        JR NZ,STBAD
        INC HL
        PUSH HL
        LD DE,RECORD+128
        OR A
        SBC HL,DE
        POP HL
        JR NZ,STPAD
        CALL CFREST
        LD A,1
        LD (LOADED),A
        RET
STBAD:  CALL CFREST
        LD DE,BADMSG
        JP DONE
STWRITE:LD A,(INTERACT)
        OR A
        CALL NZ,CONFIRM
        LD HL,RECORD
        LD DE,RECORD+1
        LD BC,127
        LD (HL),1AH
        LDIR
        LD HL,STPATH
        LD DE,RECORD
        LD BC,PATHLEN
        LDIR
        LD HL,DEVLINE
        LD BC,DEVLEN+5
        LDIR
        LD HL,CMD
STFILL: LD A,(HL)
        OR A
        JR Z,STFIN
        LD (DE),A
        INC HL
        INC DE
        JR STFILL
STFIN:  LD A,13
        LD (DE),A
        INC DE
        LD A,10
        LD (DE),A
        LD E,31
        CALL CFUSER
        XOR A
        LD (STFCB+32),A
        LD DE,RECORD
        LD C,26
        CALL 5
        LD DE,STFCB
        LD C,21
        CALL 5
        OR A
        JR NZ,STFAIL
        LD DE,STFCB
        LD C,16
        CALL 5
        INC A
        JR Z,STFAIL
        CALL CFREST
        LD DE,STOK
        JP DONE
STFAIL: CALL CFREST
        LD DE,STERR
        JP DONE
OLDUSER: DB 0
LOADED: DB 0
STFCB:  DB 2,'STARTUP SUB'
        DS 24,0
STPATH: DB 'B0:PATH B0: E0: F0: G0:',13,10
PATHLEN EQU $-STPATH
DEVLINE:DB 'B0:DEV LST='
DEVLEN EQU $-DEVLINE
ROUTE:  DB 'CRT',13,10,0
CRT:    DB 'CRT'
SER:    DB 'SER'
NUL:    DB 'NUL'
CMD:    DS 65,0
RECORD: DS 128,0
SECOND: DS 128,0
ATITLE: DB 'Startup command',0
APRE:   DB 'Pending startup command: ',0
AMSG:   DB '[ E ] Edit or replace command',13,10,'[ C ] Clear and disable command',13,10,0
AEDIT:  DB 'New command (1-64 characters): ',0
BTITLE: DB 'Cold-boot IOBYTE',0
BMSG:   DB 'Console: CRT. Pending list device: ',0
BCHOICE:DB '[ A ] CRT (65)   [ B ] SER (1)   [ C ] NUL (193)',13,10,0
PENDING:DB 'Pending change. Select S to save.',13,10,0
BADMSG: DB 'Custom or missing B31:STARTUP.SUB. Edit it directly.',13,10,'$'
STOK:   DB 'Startup settings saved for cold boot.',13,10,'$'
STERR:  DB 'Cannot save B31:STARTUP.SUB. Check disk B.',13,10,'$'

; Use the same pending startup editor as the interactive path. The factory
; command on Banked is B0:INFO (STARTUP.SUB is already executing).
CFOPTIONS:
        LD DE,DEFOPT
        CALL WORD
        JR NZ,TRYROUTE
        CALL SPACES
        JP NZ,USAGE
        CALL STREAD
        LD HL,DEFAULTCMD
        LD A,7
        JR PENDCMD
TRYROUTE:
        LD DE,CRTOPT
        CALL WORD
        LD DE,CRT
        JR Z,SETROUTE
        LD DE,SEROPT
        CALL WORD
        LD DE,SER
        JR Z,SETROUTE
        LD DE,NULOPT
        CALL WORD
        LD DE,NUL
        JR NZ,TRYCMD
SETROUTE:
        CALL SPACES
        JP NZ,USAGE
        PUSH DE
        CALL STREAD
        POP HL
        LD DE,ROUTE
        LD BC,3
        LDIR
        JP STWRITE
TRYCMD: LD A,B
        CP 11
        JP C,USAGE
        SUB 11
        CP 65
        JP NC,USAGE
        PUSH AF
        LD DE,STARTOPT
        LD B,10
        CALL SAME
        JP NZ,USAGE
        POP AF
        PUSH HL
        LD E,A
        LD D,0
        ADD HL,DE
        LD A,(HL)
        CP 34
        JP NZ,USAGE
        PUSH DE
        CALL STREAD
        POP DE
        POP HL
        LD A,E
PENDCMD:CALL STSET
        LD A,1
        LD (INTERACT),A
        LD SP,4000H
        LD HL,PENDING
        CALL PUTS
        CALL PAUSE
        JP STARTMENU
DEFOPT: DB '/DEFAULT',0
DEFAULTCMD: DB 'B0:INFO'
CRTOPT: DB '/IOBYTE=65',0
SEROPT: DB '/IOBYTE=1',0
NULOPT: DB '/IOBYTE=193',0
STARTOPT: DB '/STARTUP=',34
