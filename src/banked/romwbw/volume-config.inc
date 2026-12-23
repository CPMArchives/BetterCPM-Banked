; CONFIG uses the same service as MOUNT. Never infer kind from the letter.
VI      EQU 09400H
VF      EQU 09480H
VSHOW:  LD A,(INTERACT)
        OR A
        JP NZ,OVERVIEW
VLIST:  LD HL,VTITLE
        CALL PUTS
        XOR A
        LD (VDRV),A
VROW:   LD E,4
        CALL VCALL
        LD A,(VDRV)
        ADD A,'A'
        CALL PUTC
        LD HL,VCOL
        CALL PUTS
        LD A,(VI)
        OR A
        JR NZ,VONLINE
        LD HL,VNONE
        CALL PUTS
        JP VLINE
VONLINE:LD HL,VF
        LD B,8
        CALL VFIELD
        LD HL,VF+80
        LD B,9
        CALL VFIELD
        LD A,(VI)
        CP 5
        JR NC,VUSB
        CP 4
        LD HL,VROMHOST
        JR Z,VMEMHOST
        CP 3
        JR NZ,VSLINFO
        LD HL,VRAMHOST
VMEMHOST:
        CALL PUTS
        JR VDEVNO
VSLINFO:
        ; @show-host@
        LD HL,VFIX
        CALL PUTS
        LD A,(VI+1)
        CALL DECIMAL
        JR VDEVNO
VUSB:   LD A,(VI+2)
        OR A
        JR NZ,VPATH
        LD HL,VIMAGE
        CALL PUTS
        LD A,(VI+4)
        OR A
        LD HL,VEMPTY
        JR Z,VSTATUS
        LD HL,VOTHER
        CALL PUTS
        LD A,(VI+4)
        ADD A,'A'-1
        CALL PUTC
        JR VDEVNO
VPATH:  LD HL,VI+5
        ; @host-prefix@
        LD B,6
VHOSTLP:LD A,(HL)
        INC HL
        CP ':'
        JR Z,VHPAD
        CALL PUTC
        DJNZ VHOSTLP
        JR VSTATUS
VHPAD:  LD A,' '
        CALL PUTC
        DJNZ VHPAD
        ; @end-host-prefix@
VSTATUS:CALL PUTS
        LD A,(VI+2)
        OR A
        JR Z,VDEVNO
        LD A,(VI+127)
        OR A
        LD HL,VREADONLY
        JR NZ,VACCESS
        LD HL,VREADWRITE
VACCESS:CALL PUTS
VDEVNO: LD HL,VNUMTAG
        CALL PUTS
        LD A,(VI+3)
        CALL DECIMAL
VLINE:  CALL CRLF
        LD HL,VDRV
        INC (HL)
        LD A,(HL)
        CP 16
        JP NZ,VROW
        JP CFRETURN
; /DEVICES retains its compact command-line listing.
VDEVICES:
        LD HL,VDTITLE
        CALL PUTS
        CALL VDLIST
        JP 0
; @device-editor@
VDCOUNT EQU 16
VDDEC:  JP DECIMAL
VDMASK: LD E,9
        CALL VCALL
        LD DE,(09900H)
        RET
; In the editor the host is implicit. Both lists include its six columns.
VDDETAIL:
        LD DE,0
        LD A,(EDITING)
        OR A
        JR Z,VDHOST
        LD E,6
VDHOST:
        LD A,(VI)
        OR A
        LD HL,VDOFF
        ADD HL,DE
        JR Z,VDPRINT
        CP 4
        LD HL,VDROM
        ADD HL,DE
        JR Z,VDPRINT
        CP 3
        LD HL,VDRAM
        ADD HL,DE
        JR Z,VDPRINT
        CP 2
        JR NZ,VDVIRT
        ; @show-unit@
        LD HL,VDIDE
        ADD HL,DE
        CALL PUTS
        LD A,(VI+1)
        CALL DECIMAL
        JR VDLINK
VDVIRT: CP 6
        LD HL,VDHARD
        ADD HL,DE
        JR Z,VDPRINT
        LD HL,VDUSB
        ADD HL,DE
        CALL PUTS
        LD A,(VI+3)
        BIT 0,A
        LD HL,VSS
        JR Z,VDSIDE
        LD HL,VDS
VDSIDE: CALL PUTS
        LD A,(VI+3)
        BIT 1,A
        LD HL,VSD
        JR Z,VDDENS
        LD HL,VDD
VDDENS: CALL PUTS
        LD A,(VI+4)
        CALL DECIMAL
        LD HL,VTRK
VDPRINT:CALL PUTS
VDLINK: RET
; @device-list@
VFIELD: LD A,(HL)
        INC HL
        CALL PUTC
        DJNZ VFIELD
        RET
VLETTER:SUB 'A'
        CP 16
        JP NC,USAGE
        LD (VDRV),A
        RET
; @assignment-ui@
CFALIAS:
        LD DE,VDOPT
        CALL WORD
        JR NZ,VBTRY
        CALL SPACES
        JP NZ,USAGE
        JP VDEVICES
VBTRY:  LD DE,VBOPT
        CALL WORD
        JR NZ,VFTRY
        CALL SPACES
        CALL VGET
        CALL VLETTER
        CALL VSPACE
        CALL VNUMBER
        LD A,C
        LD (VI+10),A
        CALL VSPACE
        LD A,1
        LD (VI),A
        JP VIDCOPY
VFTRY:
        LD DE,VFOPT
        CALL WORD
        JR NZ,VTRY
        CALL SPACES
        JP NZ,USAGE
        JP DBLIST
VTRY:   LD DE,VSWOPT
        CALL WORD
        JR NZ,VREG
        CALL SPACES
        CALL VGET
        CALL VLETTER
        CALL VSPACE
        CALL VGET
        SUB 'A'
        CP 16
        JP NC,USAGE
        LD (VI),A
        CALL SPACES
        JP NZ,USAGE
        LD C,25
        CALL 5
        LD HL,VDRV
        CP (HL)
        JP Z,VLOCK
        LD HL,VI
        CP (HL)
        JP Z,VLOCK
        LD E,7
        CALL VCALL
        LD A,(VDRV)
        CALL VRESET
        LD A,(VI)
        CALL VRESET
        LD E,8
        CALL VCALL
        JP VGOOD
VREG:   LD DE,VSOPT
        CALL WORD
        JP NZ,CFOPTIONS
        CALL SPACES
VSET:   CALL VGET
        CALL VLETTER
        CALL VSPACE
VPARSE: LD DE,VROMOPT
        CALL WORD
        JR NZ,VTRYRAM
        LD A,4
        LD DE,VROMID
        JR VMEM
VTRYRAM:LD DE,VRAMOPT
        CALL WORD
        JR NZ,VHDTRY
        LD A,3
        LD DE,VRAMID
VMEM:   LD (VI),A
        XOR A
        LD (VI+1),A
        PUSH HL
        PUSH BC
        EX DE,HL
        JP VFMTCP
VHDTRY: LD DE,VHOSTHD
        CALL WORD
        JR Z,VHARD
        LD DE,VHDOPT
        CALL WORD
        JR NZ,VFOPT2
VHARD:  CALL VSPACE
        LD A,6
        JR VSETUSB
VFOPT2: LD DE,VHOSTFD
        CALL WORD
        JR Z,VFLOP
        LD DE,VUSBOPT
        CALL WORD
        JR NZ,VIDE
VFLOP:  CALL VSPACE
        LD A,5
VSETUSB:LD (VI),A
        XOR A
        LD (VI+1),A
VIDCOPY:LD DE,VI+2
        LD C,8
VCOPY:  LD A,B
        OR A
        JR Z,VPAD
        LD A,(HL)
        CP ' '
        JR Z,VPAD
        CALL VGET
        LD (DE),A
        INC DE
        DEC C
        JR NZ,VCOPY
        JP VEND
VPAD:   LD A,' '
        LD (DE),A
        INC DE
        DEC C
        JR NZ,VPAD
        JP VEND
VIDE:   LD DE,VOFF
        CALL WORD
        JR NZ,VDISK
        XOR A
        LD (VI),A
        JP VEND
VDISK:  ; @parse-host@
        LD DE,VIDEOPT
        CALL WORD
        JP NZ,USAGE
        CALL VSPACE
        ; @parse-slice@
        CALL VNUMBER
        JP VSLICE
VNUMBER:CALL VDIGIT
        LD C,A
        LD A,B
        OR A
        RET Z
        LD A,(HL)
        CP ' '
        RET Z
        LD A,C
        OR A
        JR NZ,VDTEN
        CALL VDIGIT
        LD C,A
        RET
VDTEN:  DEC A
        JP NZ,USAGE
        CALL VDIGIT
        CP 6
        JP NC,USAGE
        ADD A,10
        LD C,A
        RET
VSLICE: LD A,C
        LD (VI+1),A
        LD A,2
        LD (VI),A
        PUSH HL
        PUSH BC
        LD HL,VHDFMT
VFMTCP: LD DE,VI+2
        LD BC,8
        LDIR
        POP BC
        POP HL
VEND:   CALL SPACES
        JP NZ,USAGE
        LD A,(VI)
        CP 1
        JR Z,VBREADY
VREADY: LD A,255
        LD (VI+10),A
VBREADY:CALL DBSELECT
        LD C,25
        CALL 5
        LD HL,VDRV
        CP (HL)
        JP Z,VLOCK
        LD E,5
        CALL VCALL
VAPPLY: LD A,(VDRV)
        CALL VRESET
        LD E,6
        CALL VCALL
VGOOD:  LD DE,VOK
        JP LDDONE
VRESET: LD B,A
        LD DE,1
        INC B
        JR VMASK
VSHIFT: SLA E
        RL D
VMASK:  DJNZ VSHIFT
        LD C,37
        CALL 5
        OR A
        JP NZ,VLOCK
        RET
VCALL:  LD A,(VDRV)
        LD D,A
        LD BC,049B5H
        CALL 5
        OR A
        RET Z
        CP 4
        JP Z,VLOCK
        LD DE,VPIN
        CP 5
        JP Z,DONE
        LD DE,VERR
        CP 2
        JR NZ,VALIAS
        LD DE,VBUSY
VALIAS: CP 3
        JP NZ,DONE
        LD DE,VDUP
        JP DONE
VLOCK:  LD DE,VPROT
        JP DONE
VDIGIT: CALL VGET
        SUB '0'
        CP 10
        JP NC,USAGE
        RET
VSPACE: CALL VGET
        CP ' '
        JP NZ,USAGE
        JP SPACES
VGET:   LD A,B
        OR A
        JP Z,USAGE
        LD A,(HL)
        INC HL
        DEC B
        RET
VDOPT:  DB '/DEVICES',0
VBOPT:  DB '/BIND',0
VDTITLE:DB 'Disk drive definitions',13,10,0
VDCOLS: DB 'Host  Device description',13,10,0
VROMHOST:DB 'MD1   ROM disk (read only)',0
VDROM:  DB 'MD1   ROM disk 384 KiB',0
VROMID: DB 'ROM384  '
VROMOPT:DB 'ROM',0
VROMKEY:DB '[O] ROM disk ',0
VRAMHOST:DB 'MD0   RAM disk',0
VDRAM:  DB 'MD0   RAM disk 256 KiB',0
VRAMID: DB 'RAM256  '
VRAMOPT:DB 'RAM',0
VDIDE:  DB 'IDE0  Fixed slice ',0
VDHARD: DB 'HOST  Virtual hard disk',0
VDUSB:  DB 'HOST  Virtual floppy ',0
VDOFF:  DB '-     Unassigned',0
VSS:    DB 'SS',0
VDS:    DB 'DS',0
VSD:    DB 'SD ',0
VDD:    DB 'DD ',0
VTRK:   DB 'T',0
VSIDES: DB 13,10,'Sides [S] Single  [D] Double: ',0
VDENS:  DB 13,10,'Density [S] Single  [D] Double: ',0
VTRACKS:DB 13,10,'Tracks per side [35, 40, 77, 80]: ',0
VUNITQ: DB 'Physical device [00-15], [X] FDB workbench, ENTER returns: ',0
VNUMTAG:DB '  Device ',0
VOTHER: DB 'Media active on ',0
VDEVICE:DB '[N] IDE0 slice  [V] HOST floppy [H] HOST hard disk ',0
VRAMKEY:DB '[R] RAM disk ',0
VDISKEY:DB '[U] Disable: ',0
VNUM:   DB 13,10,'IDE0 slice [0-15]: ',0
VSWOPT: DB '/SWAP',0
VTITLE: DB 'Disk drive definitions',13,10
        DB '    Format  Capacity Device and media',13,10,0
VCOL:   DB ':  ',0
VNONE:  DB 'Unassigned',0
VFIX:   DB 'IDE0  Slice ',0
VIMAGE: DB 'HOST  ',0
VREADONLY: DB ' R/O',0
VREADWRITE: DB ' R/W',0
VEMPTY: DB 'Empty',0
VFOPT:  DB '/FORMATS',0
VSOPT:  DB '/SET',0
VHOSTHD:DB 'HOSTHD',0
VHOSTFD:DB 'HOST',0
VHDOPT: DB 'USBHD',0
VUSBOPT:DB 'USB0',0
VIDEOPT:DB 'IDE0',0
VOFF:   DB 'OFF',0
VHDFMT: DB 'HD512   '
VOK:    DB 'Drive changed. CONFIG /SAVE retains assignments.',13,10,'$'
VERR:   DB 'Incompatible device or format. Assignment unchanged.',13,10,'$'
VPIN:   DB 'Device in use by this program.',13,10,'$'
VBUSY:  DB 'Eject the mounted image with MOUNT first.',13,10,'$'
VPROT:  DB 'Boot or current drive protected.',13,10,'$'
VDUP:   DB 'Slice or device already assigned. Check CONFIG /DEVICES.',13,10,'$'
VFORM:  DB 'Disk format definitions',13,10,'IDE0  HD512   8 MiB slices 0-15',13,10
        DB 'HOST  Virtual images (select the format before MOUNT)',13,10
        DB 'RAM   CONFIG /SET M RAM uses RAM256 when available',13,10,0

VSAVETAIL:
        CALL SPACES
        JP NZ,USAGE
VSAVE:  LD DE,19
        LD BC,049B5H
        CALL 5
        LD DE,VSAVED
        OR A
        JP Z,DONE
        LD DE,VSBOOT
        CP 4
        JP Z,DONE
        LD DE,VSFAIL
        JP DONE
VSAVED: DB 'Drive assignments saved. Image mounts and RAM files are temporary.',13,10,'$'
VSBOOT: DB 'Restore A: to the boot slice before saving.',13,10,'$'
VSFAIL: DB 'Drive map write or verification failed.',13,10,'$'
