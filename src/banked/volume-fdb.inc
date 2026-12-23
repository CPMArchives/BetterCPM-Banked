; Shared Banked CONFIG transient. FDFRAM holds the validated BFDB.
; Pointers select original ID/description bytes. A000..DFFF contains
; at most 128 admitted rows. Only the selected row crosses the bank gate.
FCOUNT: DB 0
DBCOUNT:DB 0
DBINDEX:DB 0
DBREADY:DB 0
LDPTRS  EQU 08000H
DBROWS  EQU 0A000H
FDBABORT: PUSH HL
        CALL CFREST
        POP HL
        CALL PUTS
        JP 0
DBLOAD: LD A,(DBREADY)
        OR A
        RET NZ
        LD E,0
        CALL CFUSER
        ; Follow the protected system device even after CONFIG /SWAP.
        ; REPORT writes VI and VF, so keep the pending assignment private.
        LD HL,VI
        LD DE,08200H
        LD BC,12
        LDIR
        LD D,0
DBBOOT: PUSH DE
        LD E,4
        LD BC,049B5H
        CALL 5
        POP DE
        LD A,(VI)
        CP 2
        JR NZ,DBANOTHER
        LD A,(VI+3)
        OR A
        JR Z,DBSYSTEM
DBANOTHER:
        INC D
        LD A,D
        CP 16
        JR C,DBBOOT
        JP FDBMISSING
DBSYSTEM:
        LD A,D
        INC A
        LD (FDBFCB),A
        LD HL,08200H
        LD DE,VI
        LD BC,12
        LDIR
        CALL FDBLOAD
        CALL CFREST
        CALL DBDISTINCT
        XOR A
        LD (DBCOUNT),A
        LD (DBINDEX),A
DBNEXT: LD A,(DBINDEX)
        LD HL,FCOUNT
        CP (HL)
        JR Z,DBEND
        CALL FDBDESC
        PUSH HL
        POP IX
        CALL DBBUILD
        JR C,DBSKIP
        LD A,(DBCOUNT)
        CP 128
        JP NC,DBFULL
        PUSH AF
        CALL DBROW
        EX DE,HL
        LD HL,VF
        LD BC,128
        LDIR
        POP AF
        ADD A,A
        LD L,A
        LD H,080H
        PUSH IX
        POP DE
        LD (HL),E
        INC HL
        LD (HL),D
        LD HL,DBCOUNT
        INC (HL)
DBSKIP: LD HL,DBINDEX
        INC (HL)
        JR DBNEXT
DBEND:  LD A,(DBCOUNT)
        OR A
        JP Z,DBFULL
        LD (DBREADY),A
        RET
; Reject ambiguous IDs even when one entry is outside driver limits.
DBDISTINCT:
        LD IX,FDFRAM+128
        LD A,(FCOUNT)
        OR A
        RET Z
        LD C,A
DBDUPOUT:
        DEC C
        RET Z
        PUSH IX
        POP HL
        LD B,C
DBDUPIN:
        LD A,(FDBSTRIDE)
        LD E,A
        LD D,0
        ADD HL,DE
        PUSH HL
        PUSH BC
        PUSH IX
        POP DE
        LD B,8
        CALL SAME
        POP BC
        POP HL
        JP Z,DBDUPBAD
        DJNZ DBDUPIN
        LD A,(FDBSTRIDE)
        LD E,A
        LD D,0
        ADD IX,DE
        JR DBDUPOUT
DBDUPBAD:LD HL,DBDUPMSG
        JP FDBABORT
DBDUPMSG:DB 'Duplicate format ID in DISK.FDB.',13,10,0
DBFULL: LD HL,DBMSG
        JP FDBABORT
DBMSG:  DB 'DISK.FDB needs 1-128 compatible formats.',13,10,0
DBROW:  SRL A
        LD H,A
        LD L,0
        RR L
        LD DE,DBROWS
        ADD HL,DE
        RET
LDPRINT:CALL LDPOINTER
        LD B,40
        JP VFIELD
DBLIST: CALL DBLOAD
        LD HL,VFORM
        CALL PUTS
        XOR A
DBSHOW: PUSH AF
        CALL LDPRINT
        CALL CRLF
        POP AF
        INC A
        LD HL,DBCOUNT
        CP (HL)
        JR C,DBSHOW
        JP 0
DBSELECT:
        LD A,(VI)
        OR A
        RET Z
        CALL DBLOAD
        XOR A
DBFIND: PUSH AF
        CALL LDPOINTER
        LD DE,VI+2
        LD B,8
        CALL SAME
        JR Z,DBFOUND
        POP AF
        INC A
        LD HL,DBCOUNT
        CP (HL)
        JR C,DBFIND
        LD DE,VERR
        JP LDDONE
DBFOUND:POP AF
        CALL DBROW
        LD DE,VF
        LD BC,128
        LDIR
        RET

; Native hardware retains its immutable boot geometry.
DBFILTER:
        XOR A
DBTEST: PUSH AF
        CALL DBROW
        LD A,(VI)
        CP 2
        JR NZ,DBVIRT
        LD DE,VHDFMT
        LD B,8
        CALL SAME
        JR Z,DBADD
        JR DBNO
DBVIRT: CP 4
        JR NZ,DBRAM
        LD A,3
        JR DBCLASS
DBRAM:  CP 3
        JR NZ,DBIMG
        LD A,2                  ; RAM256 is separate from disk images
        JR DBCLASS
DBIMG:  SUB 5                  ; floppy 0, hard disk 1
DBCLASS:LD DE,15
        ADD HL,DE
        CP (HL)
        JR NZ,DBNO
        OR A
        JR NZ,DBADD
        DEC HL
        LD A,(VI+4)
        CP (HL)
        JR C,DBNO
        DEC HL
        LD A,(VI+3)
        AND (HL)
        CP (HL)
        JR NZ,DBNO
DBADD:  LD HL,LDTOTAL
        LD E,(HL)
        LD D,09BH
        INC (HL)
        POP AF
        LD (DE),A
        JR DBADV
DBNO:   POP AF
DBADV:  INC A
        LD HL,DBCOUNT
        CP (HL)
        JR C,DBTEST
        RET

; Convert an admitted descriptor into a BIOS row. Unsupported geometries
; are skipped. Validate allocation limits before deriving any offsets.
DBBAD:  SCF
        RET
DBBUILD:LD IY,VF
        LD HL,VF
        LD DE,VF+1
        LD BC,127
        LD (HL),0
        LDIR
        PUSH IX
        POP HL
        LD DE,VF
        LD BC,8
        LDIR
        LD DE,32
        ADD HL,DE
        LD DE,VF+17
        LD BC,15
        LDIR
        LD A,(IX+42)
        CP 3
        JR C,DBBAD
        CP 8
        JR NC,DBBAD
        LD B,A
        LD A,1
DBBS:   ADD A,A
        DJNZ DBBS
        DEC A
        CP (IX+43)
        JR NZ,DBBAD
        LD A,(IX+46)
        OR A
        LD A,(IX+43)
        JR Z,DBSM
        CP 15
        JR C,DBBAD
        SRL A
DBSM:   SRL A
        SRL A
        SRL A
        CP (IX+44)
        JR NZ,DBBAD
        LD A,(IX+48)
        CP 32
        JR NC,DBBAD
        LD HL,(VF+24)
        INC HL
        LD A,L
        AND 3
        JR NZ,DBBAD
        SRL H
        RR L
        SRL H
        RR L
        LD (DBDIR),HL
        ; Required directory blocks = ceil(directory records / block).
        DEC HL
        LD B,(IX+42)
DBDS:   SRL H
        RR L
        DJNZ DBDS
        LD A,H
        OR A
        JP NZ,DBBAD
        LD A,L
        CP 16
        JP NC,DBBAD
        INC A
        LD B,A
        LD HL,0
DBMASK: SCF
        RR H
        RR L
        DJNZ DBMASK
        LD A,H
        AND (IX+49)
        CP H
        JP NZ,DBBAD
        LD A,L
        AND (IX+50)
        CP L
        JP NZ,DBBAD
        LD A,(IX+46)
        CP 8
        JP NC,DBWIDE
        LD A,(IX+48)
        CP 4
        JP NC,DBBAD
        LD A,(IX+54)
        OR A
        JP NZ,DBBAD
        LD (DBHIGH),A
        LD HL,(VF+22)
        INC HL
        LD A,(IX+42)
        LD B,A
DBALLOC:ADD HL,HL
        JR NC,DBANEXT
        LD A,1
        LD (DBHIGH),A
DBANEXT:
        DJNZ DBALLOC
        LD (DBRECS),HL
        LD HL,0
        LD DE,(VF+17)
        LD B,(IX+53)
        INC B
        JR DBOFFT
DBOFF:  ADD HL,DE
        JP C,DBBAD
DBOFFT: DJNZ DBOFF
        LD (DBSTART),HL
        LD DE,(DBRECS)
        ADD HL,DE
        JR NC,DBFIT
        LD A,1
        LD (DBHIGH),A
DBFIT:  LD (DBRECS),HL
        LD A,(IX+58)
        CP 080H
        JP Z,DBLINEAR
        AND 09CH
        JP NZ,DBBAD
        LD A,(DBHIGH)
        OR A
        JP NZ,DBBAD
        LD A,(IX+41)
        OR A
        JP NZ,DBBAD
        LD A,(IX+40)
        DEC A
        CP 40
        JP NC,DBBAD
        LD A,(IX+58)
        AND 3
        LD (IY+13),A
        LD A,(IX+57)
        LD (IY+14),A
        BIT 0,(IX+58)
        JR Z,DBTRK
        ADD A,A
        JP C,DBBAD
DBTRK:  LD (IY+32),A
        LD B,A
        LD HL,0
        LD DE,(VF+17)
DBMUL:  ADD HL,DE
        DJNZ DBMUL
        LD DE,8192
        OR A
        SBC HL,DE
        JP NC,DBBAD
        ADD HL,DE
        LD DE,(DBRECS)
        OR A
        SBC HL,DE
        JP C,DBBAD
        ADD HL,DE
        LD (DBRECS),HL
        LD A,(IX+55)
        LD (IY+33),A
        LD A,(IX+56)
        LD (IY+34),A
        LD A,(IX+58)
        CALL FDBFLAGS
        LD (VF+35),A
        XOR A
        LD (VF+28),A
        LD (VF+29),A
        LD A,1
        LD B,(IX+56)
        INC B
        JR DBSCT
DBSC:   ADD A,A
DBSCT:  DJNZ DBSC
        LD (DBRPS),A
        LD B,(IX+55)
        XOR A
        LD HL,DBRPS
DBSP:   ADD A,(HL)
        JP C,DBBAD
        DJNZ DBSP
        CP (IX+40)
        JP NZ,DBBAD
        ; Rank each ID in physical order, expanding each sector to
        ; consecutive 128-byte records. IDs need not begin at 0 or 1.
        LD L,(IX+60)
        LD H,(IX+61)
        LD DE,FDFRAM
        ADD HL,DE
        LD (DBIDS),HL
        LD DE,VF+36
        LD B,(IX+55)
DBID:   PUSH BC
        LD A,(HL)
        INC HL
        PUSH HL
        LD HL,(DBIDS)
        LD B,(IX+55)
        LD C,0
DBRANK: CP (HL)
        JR C,DBNEXTID
        JR Z,DBNEXTID
        INC C
DBNEXTID:INC HL
        DJNZ DBRANK
        LD A,(DBRPS)
        LD B,A
        PUSH BC
        XOR A
DBBASE: ADD A,C
        DJNZ DBBASE
        POP BC
DBQUART:LD (DE),A
        INC A
        INC DE
        DJNZ DBQUART
        POP HL
        POP BC
        DJNZ DBID
        CALL DBDIRECTORY
        RET C
        LD HL,(DBRECS)
        PUSH HL
        LD DE,63
        ADD HL,DE
        LD B,6
        CALL DBSHR
        LD A,L
        LD (VF+12),A
        POP HL
        CALL DBBYTES
        LD HL,(DBRECS)
        LD B,3
        CALL DBSHR
        LD DE,DBKIB
        JP DBCAP
DBHIGH: DB 0
DBIDS:  DW 0
DBDIR:  DW 0
DBRECS: DW 0
DBSTART:DW 0
DBRPS:  DB 0

; OFF is a whole number of tracks. Build DUP's quarter-sector masks
; relative to the first touched host sector, respecting skew.
DBDIRECTORY:
        LD HL,(DBDIR)
        LD A,H
        OR A
        JP NZ,DBBAD
        LD A,L
        CP 89
        JP NC,DBBAD
        LD B,L
        LD HL,(DBSTART)
        LD DE,(DBDIR)
        ADD HL,DE
        LD DE,(DBRECS)
        OR A
        SBC HL,DE
        JR Z,DBDIRGO
        JP NC,DBBAD
DBDIRGO:LD HL,(DBSTART)
        LD DE,VF+36
DBDLOOP:PUSH BC
        PUSH HL
        PUSH DE
        LD A,(DE)
        LD E,A
        LD D,0
        ADD HL,DE
        LD A,L
        AND 3
        LD B,A
        INC B
        XOR A
        SCF
DBDMASK:RLA
        DJNZ DBDMASK
        PUSH AF
        LD B,2
        CALL DBSHR
        EX DE,HL
        LD HL,(DBSTART)
        LD B,2
        CALL DBSHR
        EX DE,HL
        LD (VF+102),DE
        OR A
        SBC HL,DE
        LD A,L
        CP 22
        JR NC,DBDFAIL
        INC A
        CP (IY+104)
        JR C,DBDOR
        LD (IY+104),A
DBDOR:  LD DE,VF+106
        ADD HL,DE
        POP AF
        OR (HL)
        LD (HL),A
        POP DE
        POP HL
        POP BC
        INC DE
        LD A,E
        SUB 0A4H               ; low byte of VF+36
        CP (IX+40)
        JR NZ,DBDNEXT
        LD DE,VF+36
        LD A,(IX+40)
        ADD A,L
        LD L,A
        JR NC,DBDNEXT
        INC H
DBDNEXT:DJNZ DBDLOOP
        OR A
        RET
DBDFAIL:POP AF
        POP DE
        POP HL
        POP BC
        SCF
        RET

; The current wide BDOS uses 128 records/block, 128 blocks/track,
; and a full 4096-byte bitmap. Check every one of those assumptions.
DBWIDE: LD HL,(VF+22)
        LD DE,07FFFH
        OR A
        SBC HL,DE
        JP NZ,DBBAD
        LD HL,(VF+17)
        LD DE,04000H
        OR A
        SBC HL,DE
        JP NZ,DBBAD
        LD A,(IX+42)
        CP 7
        JP NZ,DBBAD
        LD A,(IX+53)
        OR (IX+54)
        JP NZ,DBBAD
        LD (DBSTART),A
        LD (DBSTART+1),A
        LD HL,0100H
        LD (VF+34),HL
        LD HL,0010H
        LD (VF+100),HL
        LD HL,02000H
        LD (VF+10),HL
        LD HL,512
        JR DBLSET
DBLINEAR:
        LD A,(IX+41)
        OR A
        JP NZ,DBBAD
        LD A,(IX+40)
        CP 64
        JR Z,DB64
        CP 128
        JP NZ,DBBAD
DB64:   LD C,A
        LD HL,(DBRECS)
        DEC A
        AND L
        JP NZ,DBBAD
        CALL DBBYTES
        LD HL,(DBRECS)
        LD B,2
        CALL DBSHR
        LD A,(DBHIGH)
        OR A
        JR Z,DBSECT
        SET 6,H
DBSECT: LD (VF+98),HL
        LD B,4
        CALL DBSHR
        LD (VF+96),HL
        LD A,C
        CP 64
        JR Z,DBTRACK
        SRL H
        RR L
DBTRACK:LD (VF+34),HL
        LD HL,(VF+96)
        LD A,H
        OR A
        JR NZ,DBMEGS
        LD A,L
        CP 128
        JR NC,DBMEGS
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,DBKIB
        JR DBCAPSET
DBMEGS: LD DE,64
        ADD HL,DE
        LD B,7
        CALL DBSHR
DBLSET: LD DE,DBMIB
DBCAPSET:CALL DBCAP
        LD A,(IX+58)
        CP 080H
        JP NZ,DBBAD
        LD A,(IX+51)
        OR (IX+52)
        JP NZ,DBBAD
        LD L,(IX+62)
        LD H,(IX+63)
        LD DE,FDFRAM
        ADD HL,DE
        LD A,(HL)
        CP 084H
        JP NZ,DBBAD
        INC HL
        LD A,(HL)
        CP 4
        JP NZ,DBBAD
        INC HL
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD C,(HL)
        INC HL
        LD B,(HL)
        INC HL
        LD A,(HL)
        OR B
        JP NZ,DBBAD
        EX DE,HL
        LD A,(IX+56)
        ADD A,7
        LD B,A
        LD E,C
        LD D,0
DBEXT:  ADD HL,HL
        RL E
        RL D
        JP C,DBBAD
        DJNZ DBEXT
        LD BC,(VF+8)
        OR A
        SBC HL,BC
        JP NZ,DBBAD
        LD HL,(VF+10)
        OR A
        SBC HL,DE
        JP NZ,DBBAD
        LD HL,(DBSTART)
        LD B,2
        CALL DBSHR
        LD (VF+102),HL
        LD HL,(DBDIR)
        LD A,L
        AND 3
        JP NZ,DBBAD
        LD B,2
        CALL DBSHR
        LD (VF+104),HL
        LD (IY+15),1
        LD HL,VF
        LD DE,VROMID
        LD B,8
        CALL SAME
        JR NZ,DBNOTROM
        LD (IY+15),3
        OR A
        RET
DBNOTROM:LD HL,VF
        LD DE,VRAMID
        LD B,8
        CALL SAME
        JR NZ,DBREGULAR
        LD (IY+15),2
DBREGULAR:OR A
        RET
DBSHR:  SRL H
        RR L
        DJNZ DBSHR
        RET
DBBYTES:LD A,(DBHIGH)
        LD E,A
        LD D,0
DBNZ:   LD B,7
DBSHIFT:ADD HL,HL
        RL E
        DJNZ DBSHIFT
        LD (VF+8),HL
        LD (VF+10),DE
        RET
DBKIB:  DB ' KiB'
DBMIB:  DB ' MiB'
DBCAP:  PUSH DE
        LD DE,VF+80
        LD A,32
        LD B,16
DBPAD:  LD (DE),A
        INC DE
        DJNZ DBPAD
        LD DE,VF+80
        LD BC,100
        CALL DBDIG
        LD A,(VF+80)
        CP 32
        JR Z,DBTEN
        LD B,0
        LD C,10
        CALL DBDIG0
        JR DBONE
DBTEN:  LD BC,10
        CALL DBDIG
DBONE:  LD A,L
        ADD A,'0'
        LD (DE),A
        INC DE
        POP HL
        LD BC,4
        LDIR
        OR A
        RET
DBDIG:  LD A,H
        OR A
        JR NZ,DBDIG0
        LD A,L
        CP C
        RET C
DBDIG0: LD A,'0'-1
DBDIV:  INC A
        OR A
        SBC HL,BC
        JR NC,DBDIV
        ADD HL,BC
        LD (DE),A
        INC DE
        RET
