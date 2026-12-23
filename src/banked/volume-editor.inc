; CONFIG.COM only. Keep the live rows, including saved custom geometries,
; separate from the current FDB. Nothing points here after the transient exits.
LDVEC   EQU 09B00H
OWNERS  EQU 08300H             ; physical device or FF, indexed by letter
DRAFT   EQU 08310H             ; FF absent, FD retained, else FDB index
LIVE    EQU 08400H             ; 16 normalized rows (128 bytes each)
LPRINT: JP LDPRINT
LDDONE: JP DONE
OVERVIEW:
        LD SP,4000H
        XOR A
        LD (EDITING),A
        CALL DBLOAD
        XOR A
OVREAD: LD (VDRV),A
        LD E,4
        CALL VCALL
        LD A,(VI)
        OR A
        LD A,255
        JR Z,OVSTORE
        CALL LIVEPTR
        LD A,(VI)
        CP 2
        JR NZ,OVSAVE
        LD A,(VI+3)
        OR A
        JR NZ,OVSAVE
        LD (BOOTROW),HL
OVSAVE: XOR A                  ; REPORT stamps the device in binding byte 0
        LD (VF+16),A           ; restore normalized DISK.FDB row before reuse
        EX DE,HL
        LD HL,VF
        LD BC,128
        LDIR
        LD A,(VI+3)
OVSTORE:LD HL,OWNERS
        CALL BYDRV
        LD (HL),A
        LD A,(VDRV)
        INC A
        CP 16
        JR C,OVREAD
        XOR A
        LD (EDUNIT),A
        CALL OVHEAD
OVUNIT: LD A,(EDUNIT)
        LD (VDRV),A
        CALL VDMASK
        XOR A
        LD (USED),A
OVPAIR: LD (VDRV),A
        LD HL,OWNERS
        CALL BYDRV
        LD A,(EDUNIT)
        CP (HL)
        JR NZ,OVNEXT
        CALL OVROW
OVNEXT: LD A,(VDRV)
        INC A
        CP 16
        JR C,OVPAIR
        LD A,(USED)
        OR A
        JR NZ,OVEND
        LD A,16                 ; sentinel for an unassigned device
        LD (VDRV),A
        CALL OVROW
OVEND:
        LD HL,EDUNIT
        INC (HL)
        LD A,(HL)
        CP 16
        JR C,OVUNIT
        JP OVASK

; Print the device only once, repeating it at the top of a new page.
OVROW:  CALL OVLINE
        LD A,(LINES)
        CP 20
        JR Z,OVFULL
        LD A,(USED)
        OR A
        JR Z,OVFULL
        LD B,5
        CALL BLANKS
        CALL LETTEROUT
        LD B,38
        CALL BLANKS
        JR OVFMT
OVFULL: CALL EDNUM
        LD HL,VDSEP
        CALL PUTS
        LD A,(VDRV)
        CP 16
        JR Z,OVEMPTY
        CALL LETTEROUT
        LD B,7
        JR OVGAP
OVEMPTY:LD HL,DASHES
        CALL PUTS
        LD B,6
OVGAP:  CALL BLANKS
        CALL VDDETAIL
        LD A,(VI)
        LD B,15
        OR A
        JR Z,OVPAD
        LD B,9
        CP 4
        JR Z,OVPAD
        CP 3
        JR Z,OVPAD
        LD B,8
        CP 6
        JR Z,OVPAD
        LD B,2
        CP 5
        JR Z,OVPAD
        LD B,12
        LD A,(VI+1)
        CP 10
        JR C,OVPAD
        DEC B
OVPAD:  CALL BLANKS
        LD A,(VDRV)
        CP 16
        JR NZ,OVFMT
        LD HL,DASHES
        CALL PUTS
        JP CRLF
OVFMT:  LD A,1
        LD (USED),A
        CALL LIVEPTR
        LD A,(VI)
        CP 2
        JR NZ,OVNAME
        LD B,8
        CALL TRIM
        JR OVOUT
OVNAME: CALL DESCR
OVOUT:  CALL VFIELD
        JP CRLF
OVASK:  LD HL,VUNITQ
        CALL VDINPUT
        OR A
        JP Z,CFBACK
        CP 1
        JR NZ,OVDIG
        LD A,(INBUF+2)
        CP 'X'
        JP Z,EDITDRIVE
OVDIG:  CALL TWODIG
        CP 16
        JP NC,OVERVIEW
        JP EDOPEN
OVLINE: LD HL,LINES
        DEC (HL)
        RET NZ
        LD HL,MORE
        CALL PUTS
        CALL KEY
        CP 3
        JP Z,CFBACK
        CALL OVHEAD
        JR OVLINE
OVHEAD: CALL UI_CLEAR
        LD HL,OVTITLE
        CALL PUTS
        LD A,21
        LD (LINES),A
        RET
BLANKS: LD A,' '
        CALL PUTC
        DJNZ BLANKS
        RET
EDNUM:  LD A,(EDUNIT)
        CP 10
        JR NC,EDDEC
        LD A,'0'
        CALL PUTC
EDDEC:  LD A,(EDUNIT)
        JP DECIMAL
LETTEROUT:
        LD A,(VDRV)
        ADD A,'A'
        JP PUTC
BYDRV:  PUSH AF
        LD A,(VDRV)
        ADD A,L
        LD L,A
        POP AF
        RET
LIVEPTR:LD A,(VDRV)
        CALL DBROW
        LD DE,LIVE-DBROWS
        ADD HL,DE
        OR A
        RET
; Only label a saved format from the FDB if the actual geometry matches.
DESCR:  XOR A
DESNEXT:PUSH HL
        PUSH AF
        EX DE,HL
        PUSH DE
        CALL DBROW
        POP DE
        LD B,128
        CALL SAME
        POP BC
        POP HL
        LD A,B
        JR Z,DESFOUND
        INC A
        LD DE,DBCOUNT
        EX DE,HL
        CP (HL)
        EX DE,HL
        JR C,DESNEXT
        LD B,8
        JR TRIM
DESFOUND:
        CALL LDPOINTER
        LD DE,8
        ADD HL,DE
        LD B,32
TRIM:   PUSH HL
        LD E,B
        LD D,0
        ADD HL,DE
TRIMLP: DEC HL
        LD A,(HL)
        CP ' '
        JR NZ,TRIMOK
        DJNZ TRIMLP
        INC B
TRIMOK: POP HL
        RET

EDOPEN: LD (EDUNIT),A
        LD (VDRV),A
        CALL VDMASK
        LD A,(VI+126)
        LD (HASRAM),A
        LD A,(VI+125)
        LD (HASROM),A
        LD HL,VI
        LD DE,PROFILE
        LD BC,5
        LDIR
        LD A,1
        LD (EDITING),A
        XOR A
        LD (SKIPN),A
EDINIT: LD (VDRV),A
        LD HL,OWNERS
        CALL BYDRV
        LD A,(EDUNIT)
        CP (HL)
        LD A,255
        JR NZ,EDHOLE
        LD A,253
EDHOLE: CALL DRAFTP
        LD (HL),A
        LD A,(VDRV)
        INC A
        CP 16
        JR C,EDINIT
LDEDIT: LD SP,4000H
        CALL UI_CLEAR
        LD HL,EDTITLE
        CALL PUTS
        CALL EDNUM
EDDESC: LD HL,EDTYPE
        CALL PUTS
        CALL EDLOAD
        CALL VDDETAIL
        LD A,(PROFILE)
        CP 2
        JR NZ,EDVIRT
        LD HL,EDSLICE
        CALL PUTS
        JR EDFMTS
EDVIRT: CP 5
        JR NZ,EDFMTS
        LD HL,EDGEOM
        CALL PUTS
        LD A,(PROFILE+3)
        AND 1
        CALL EDSD
        LD HL,EDDENS
        CALL PUTS
        LD A,(PROFILE+3)
        AND 2
        CALL EDSD
        LD HL,EDTRACK
        CALL PUTS
        LD A,(PROFILE+4)
        CALL DECIMAL
EDFMTS: LD HL,EDLET
        CALL PUTS
        XOR A
        LD (NKEYS),A
        LD (NSEEN),A
EDLOOP: LD (VDRV),A
        CALL DRAFTP
        LD A,(HL)
        INC A
        JR Z,EDNEXT
        LD HL,NSEEN
        INC (HL)
        LD A,(SKIPN)
        CP (HL)
        JR NC,EDNEXT
        LD A,(NKEYS)
        CP 9
        JR NC,EDNEXT
        LD HL,NKEYS
        INC (HL)
        LD B,4
        CALL BLANKS
        CALL LETTEROUT
        LD B,2
        CALL BLANKS
        CALL ROWPTR
        JR C,EDPRINT
        PUSH HL
        CALL EDVALID
        POP HL
        JR NZ,EDPRINT
        CALL DESCR
        CALL VFIELD
        CALL CRLF
        JR EDNEXT
EDPRINT:LD HL,NEEDS
        CALL PUTS
EDNEXT: LD A,(VDRV)
        INC A
        CP 16
        JP C,EDLOOP
        LD A,(NSEEN)
        OR A
        JR NZ,EDHAS
        LD HL,EDNONE
        CALL PUTS
        JR EDACT
EDHAS:  CP 10
        JR C,EDACT
        LD HL,EDMORE
        CALL PUTS
EDACT:  LD HL,EDACTIONS
        CALL PUTS
        CALL CHOICE
        CP 3
        JP Z,OVERVIEW
        CP 'S'
        JP Z,EDAPPLY
        CP 'X'
        JP Z,EDWORK
        CP 'A'
        JP Z,EDKIND
        CP '.'
        JR Z,EDPAGE
        CP ','
        JR Z,EDPAGE
        CP '-'
        JR Z,EDMINUS
        CP '+'
        JP NZ,EDPROP
        LD HL,ADDQ
        CALL EDLETTER
        ; Only EDSELECT modifies the draft. Ctrl-C is safe even when
        ; replacing an existing format or selecting another device's letter.
        CALL EDLOAD
        LD A,(VI)
        OR A
        JP Z,EDOFF
        XOR A
        LD (LDTOTAL),A
        CALL DBFILTER
        LD A,(LDTOTAL)
        OR A
        JP Z,EDNOFMT
        XOR A
        JP LDPAGE
EDSELECT:
        CALL DRAFTP
        LD (HL),A
        ; Show the page containing the newly selected letter.
        LD A,(VDRV)
        LD B,A
        LD HL,DRAFT
        LD C,0
        OR A
        JR Z,EDPAGE1
EDCOUNT:LD A,(HL)
        INC A
        JR Z,EDPASS
        INC C
EDPASS: INC HL
        DJNZ EDCOUNT
        LD A,C
        CP 9
        JR C,EDPAGE1
        LD A,9
        JR EDSET
EDMINUS:LD HL,REMOVEQ
        CALL EDLETTER
        CALL DRAFTP
        LD (HL),255
EDPAGE1:XOR A
        JR EDSET
EDPAGE: LD A,(NSEEN)
        CP 10
        JP C,LDEDIT
        LD A,(SKIPN)
        XOR 9
EDSET:  LD (SKIPN),A
        JP LDEDIT
EDLETTER:
        CALL PUTS
        CALL KEY
        SUB 'A'
        CP 16
        JP NC,LDEDIT
        LD (VDRV),A
        RET
EDWORK: LD HL,WORKQ
        CALL PUTS
        CALL KEY
        CP 'Y'
        JP NZ,LDEDIT
        JP EDITDRIVE
EDSD:   LD HL,EDSINGLE
        JR Z,EDWORD
        LD HL,EDDOUBLE
EDWORD: JP PUTS
LDLABEL:ADD A,'A'
        PUSH AF
        LD A,'['
        CALL PUTC
        POP AF
        CALL PUTC
        LD HL,EDEND
        JP PUTS
EDLOAD: LD HL,PROFILE
        LD DE,VI
        LD BC,5
        LDIR
        RET
DRAFTP: LD HL,DRAFT
        JP BYDRV
ROWPTR: CALL DRAFTP
        LD A,(HL)
        CP 253
        JP Z,LIVEPTR
        CCF
        RET C
        JP DBROW
EDCANCEL:
        LD A,(EDITING)
        OR A
        JP NZ,LDEDIT
        JP CFBACK
EDKIND: LD HL,VDEVICE
        CALL PUTS
        LD A,(HASRAM)
        OR A
        JR Z,EDNORAM
        LD HL,VRAMKEY
        CALL PUTS
EDNORAM:LD A,(HASROM)
        OR A
        LD HL,VROMKEY
        CALL NZ,PUTS
        LD HL,VDISKEY
        CALL PUTS
        CALL KEY
        CP 'R'
        JR NZ,EDNOTR
        LD A,(HASRAM)
        OR A
        JP Z,LDEDIT
        LD A,3
        JR EDKSET
EDNOTR: CP 'O'
        JR NZ,EDNOTO
        LD A,(HASROM)
        OR A
        JP Z,LDEDIT
        LD A,4
        JR EDKSET
EDNOTO: CP 'V'
        JR NZ,EDHARD
        LD A,(PROFILE)
        CP 5
        JP Z,LDEDIT
        LD A,3
        LD (PROFILE+3),A
        LD A,80
        LD (PROFILE+4),A
        LD A,5
        JR EDKSET
EDHARD: CP 'H'
        JR NZ,EDOTHER
        LD A,6
        JR EDKSET
EDOTHER:CP 'U'
        JR NZ,EDNATIVE
        XOR A
EDKSET: LD (PROFILE),A
        JP LDEDIT
EDNATIVE:
        CP 'N'
        JP NZ,LDEDIT
EDSL:   ; @choose-host@
        LD HL,VNUM
        CALL VDINPUT
        CALL TWODIG
        CP 64
        JP NC,LDEDIT
        LD (PROFILE+1),A
        LD A,2
        JR EDKSET
EDPROP: LD B,A
        LD A,(PROFILE)
        CP 5
        JR Z,EDCAP
        CP 2
        JP NZ,LDEDIT
        LD A,B
        CP '1'
        JR Z,EDSL
        JP LDEDIT
EDCAP:  LD A,B
        LD C,1
        LD HL,VSIDES
        CP '1'
        JR Z,EDBIT
        INC C
        LD HL,VDENS
        CP '2'
        JR Z,EDBIT
        CP '3'
        JP NZ,LDEDIT
        LD HL,VTRACKS
        CALL VDINPUT
        CALL TWODIG
        CP 35
        JR Z,EDSETT
        CP 40
        JR Z,EDSETT
        CP 77
        JR Z,EDSETT
        CP 80
        JP NZ,LDEDIT
EDSETT: LD (PROFILE+4),A
        JP LDEDIT
EDBIT:  CALL PUTS
        PUSH BC
        CALL KEY
        POP BC
        LD HL,PROFILE+3
        CP 'D'
        JR Z,EDSETB
        CP 'S'
        JP NZ,LDEDIT
        LD A,C
        CPL
        AND (HL)
        JR EDSAVEB
EDSETB: LD A,C
        OR (HL)
EDSAVEB:LD (HL),A
        JP LDEDIT
TWODIG: LD A,(INBUF+1)
        DEC A
        CP 2
        JR NC,EDINV
        LD B,A
        LD A,(INBUF+2)
        SUB '0'
        CP 10
        JR NC,EDINV
        INC B
        DEC B
        RET Z
        ADD A,A
        LD C,A
        ADD A,A
        ADD A,A
        ADD A,C
        LD C,A
        LD A,(INBUF+3)
        SUB '0'
        CP 10
        JR NC,EDINV
        ADD A,C
        RET
EDINV:  LD A,255
        RET

; Check the complete replacement before changing any live links.
; Operation 11 protects the target. Operation 5 with OFF checks each
; source independently of the target's old capabilities.
EDAPPLY:LD A,(EDUNIT)
        LD (VDRV),A
        CALL EDLOAD
        LD E,11
        CALL VCALL
        LD HL,(09900H)
        LD (RESETSET),HL
        LD A,(PROFILE)
        OR A
        JR NZ,EDLIMIT
        LD A,(NSEEN)
        OR A
        JP NZ,EDOFF
        JR EDALL
EDLIMIT:CP 5
        JR NC,EDALL
        LD A,(NSEEN)
        CP 2
        JP NC,EDONE
EDALL:  XOR A
EDPRE:  LD (VDRV),A
        CALL DRAFTP
        LD A,(HL)
        CP 255
        JR Z,EDADV
        CALL ROWPTR
        JP C,EDBAD
        PUSH HL
        CALL EDVALID
        POP HL
        JP NZ,EDBAD
        LD A,(PROFILE)
        CP 4
        JR Z,EDMEM
        CP 3
        JR NZ,EDOWNER
EDMEM:
        ; Operation 11 returned the physical RAM geometry in VF.
        LD DE,VF
        LD B,80
        CALL SAME
        JP NZ,EDBAD
EDOWNER:
        LD HL,OWNERS
        CALL BYDRV
        LD A,(EDUNIT)
        CP (HL)
        JR Z,EDADV
        LD A,(HL)
        CP 255
        JR Z,EDFREE
        PUSH AF
        CALL CRLF
        LD HL,MOVEQ
        CALL PUTS
        CALL LETTEROUT
        LD HL,MOVEFROM
        CALL PUTS
        POP AF
        CALL DECIMAL
        LD HL,MOVEEND
        CALL PUTS
        CALL KEY
        CP 'Y'
        JP NZ,LDEDIT
EDFREE: XOR A
        LD (VI),A
        LD E,5
        CALL VCALL
        LD A,(VDRV)
        LD B,A
        INC B
        LD HL,1
        JR EDBITQ
EDSHIFT:ADD HL,HL
EDBITQ: DJNZ EDSHIFT
        LD DE,(RESETSET)
        LD A,L
        OR E
        LD L,A
        LD A,H
        OR D
        LD H,A
        LD (RESETSET),HL
EDADV:  LD A,(VDRV)
        INC A
        CP 16
        JP C,EDPRE
        LD C,25
        CALL 5
        LD B,A
        INC B
        LD HL,(RESETSET)
EDCUR:  SRL H
        RR L
        DJNZ EDCUR
        JP C,VLOCK
        LD DE,(RESETSET)
        LD C,37
        CALL 5
        OR A
        JP NZ,VLOCK
        LD A,(EDUNIT)
        LD (VDRV),A
        CALL EDLOAD
        LD E,12
        CALL VCALL
        XOR A
EDWRITE:LD (VDRV),A
        CALL ROWPTR
        JR C,EDWNEXT
        LD DE,VF
        LD BC,128
        LDIR
        LD HL,VF
        LD DE,VI+2
        LD BC,8
        LDIR
        LD A,1
        LD (VI),A
        LD A,(EDUNIT)
        LD (VI+10),A
        LD E,6
        CALL VCALL
EDWNEXT:LD A,(VDRV)
        INC A
        CP 16
        JR C,EDWRITE
        JP OVERVIEW
; Z when a row is compatible with the pending capabilities.
EDVALID:LD A,(PROFILE)
        CP 2
        JR Z,EDNAT
        CP 4
        LD A,3
        JR Z,EDCLASS
        LD A,(PROFILE)
        CP 3
        JR NZ,EDIMG
        LD A,2                  ; RAM256 is separate from disk images
        JR EDCLASS
EDIMG:  SUB 5                  ; floppy 0, hard disk 1
EDCLASS:LD DE,15
        ADD HL,DE
        CP (HL)
        RET NZ
        OR A
        JR Z,EDGEO
        XOR A
        RET
EDGEO:  DEC HL
        LD A,(PROFILE+4)
        CP (HL)
        RET C
        DEC HL
        LD A,(PROFILE+3)
        AND (HL)
        CP (HL)
        RET
EDNAT:  LD DE,(BOOTROW)
        LD B,80
        JP SAME
EDOFF:  LD HL,EDOFFMSG
        JR EDERROR
EDONE:  LD HL,EDONEMSG
        JR EDERROR
EDNOFMT:LD HL,EDNOMSG
        JR EDERROR
EDBAD:  CALL LETTEROUT
        LD HL,EDBADMSG
EDERROR:CALL PUTS
        LD HL,EDRETRY
        CALL PUTS
        CALL KEY
        JP LDEDIT
EDBADMSG:DB ': Select a compatible format with [+] or remove this drive with [-].',0
EDOFFMSG:DB 'Device disabled. Choose a device type with [A] or remove drives with [-].',0
EDONEMSG:DB 'Memory disks and native slices allow one drive. Remove extra drives with [-].',0
EDNOMSG:DB 'No compatible formats in DISK.FDB. Check the device settings.',0
EDRETRY:DB 13,10,'Press ENTER to edit.',0
OVTITLE:DB 'Disk drive configuration',13,10
        DB 'Dev  Drives  Host  Device description       Disk formats',13,10,0
MORE:   DB 'ENTER continues, ^C returns',0
DASHES: DB '--',0
EDTITLE:DB 'Physical device ',0
EDLET:  DB 13,10,13,10,'Logical drives',13,10,0
EDNONE: DB '    --',13,10,0
EDTYPE: DB 13,10,'[A] Device type    ',0
EDSLICE:DB 13,10,'    [1] Change slice number',0
EDGEOM: DB 13,10,'    [1] Sides      ',0
EDDENS: DB 13,10,'    [2] Density    ',0
EDTRACK:DB 13,10,'    [3] Tracks     ',0
EDSINGLE:DB 'Single',0
EDDOUBLE:DB 'Double',0
EDEND:  DB '] ',0
NEEDS:  DB '---SELECT FORMAT---',13,10,0
EDMORE: DB '[,] [.] Other assignments',13,10,0
EDACTIONS:DB 13,10,'[+] Add or change format    [-] Remove logical drive',13,10
        DB '[S] Apply changes    [X] FDB workbench    ^C Discard',13,10,0
WORKQ:  DB 'Discard draft and open FDB workbench? [Y/N] ',0
ADDQ:   DB 'Add which logical drive? [A-P] ',0
REMOVEQ:DB 'Remove which logical drive? [A-P] ',0
MOVEQ:  DB 'Move drive ',0
MOVEFROM:DB ' from device ',0
MOVEEND:DB '? [Y/N] ',0
HASROM: DB 0
HASRAM: DB 0
PROFILE:DS 5,0
EDUNIT: DB 0
NKEYS:  DB 0
SKIPN:  DB 0
NSEEN:  DB 0
LINES:  DB 0
EDITING:DB 0
USED:   DB 0
RESETSET:DW 0
BOOTROW:DW 0
