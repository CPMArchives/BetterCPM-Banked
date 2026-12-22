; CONFIG uses the same service as MOUNT. Never infer kind from the letter.
VI      EQU 09400H
VF      EQU 09480H
VSHOW:  LD A,(INTERACT)
        OR A
        JP NZ,VDEVICES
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
        JR VLINE
VONLINE:LD HL,VF
        LD B,8
        CALL VFIELD
        LD HL,VF+80
        LD B,9
        CALL VFIELD
        LD A,(VI)
        CP 5
        JR NC,VUSB
        LD HL,VFIX
        CALL PUTS
        LD A,(VI+1)
        CALL DECIMAL
        JR VDEVNO
VUSB:   LD HL,VIMAGE
        CALL PUTS
        LD A,(VI+4)
        OR A
        LD HL,VEMPTY
        JR Z,VSTATUS
        LD A,(VI+2)
        OR A
        JR NZ,VPATH
        LD HL,VOTHER
        CALL PUTS
        LD A,(VI+4)
        ADD A,'A'-1
        CALL PUTC
        JR VDEVNO
VPATH:  LD HL,VI+10
VSTATUS:CALL PUTS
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
; C edits a device. No drive letter or format is selected here.
VDEVICES:
        LD HL,VDTITLE
        CALL PUTS
        CALL VDLIST
        LD A,(INTERACT)
        OR A
        JP Z,0
        CALL VUNIT
        LD (VDRV),A
        LD HL,VDEVICE
        CALL PUTS
        CALL KEY
        CP 'H'
        JR NZ,VDOTHER
        LD A,6
        LD (VI),A
        JR VDREADY
VDOTHER:CP 'V'
        JR Z,VDCAPS
        CP 'U'
        JR NZ,VDNATIVE
        XOR A
        LD (VI),A
        JR VDREADY
VDNATIVE:CP 'N'
        JP NZ,CFBACK
        LD HL,VNUM
        CALL VREAD
        LD (VI+1),A
        LD A,2
        LD (VI),A
        JR VDREADY
VDCAPS: LD A,5
        LD (VI),A
        LD HL,VSIDES
        CALL VDOUBLE
        LD (VI+3),A
        LD HL,VDENS
        CALL VDOUBLE
        ADD A,A
        LD HL,VI+3
        OR (HL)
        LD (HL),A
        LD HL,VTRACKS
        CALL VDINPUT
        CALL VINPUT
        LD A,B
        CP 2
        JP NZ,USAGE
        CALL VDIGIT
        ADD A,A
        LD C,A
        ADD A,A
        ADD A,A
        ADD A,C
        LD C,A
        CALL VDIGIT
        ADD A,C
        LD (VI+4),A
VDREADY:LD E,11
        CALL VCALL
        LD C,25
        CALL 5
        LD B,A
        INC B
        LD HL,(09900H)
VDTEST: SRL H
        RR L
        DJNZ VDTEST
        JP C,VLOCK
        LD HL,VDWARN
        CALL PUTS
        CALL KEY
        CP 'Y'
        JP NZ,CFBACK
        CALL CRLF
        LD DE,(09900H)
        LD C,37
        CALL 5
        OR A
        JP NZ,VLOCK
        LD E,12
        CALL VCALL
        LD HL,VDOK
        CALL PUTS
        CALL KEY
        JP PHYSMENU
VDCOUNT EQU 16
VDDEC:  JP DECIMAL
VDMASK: LD E,9
        CALL VCALL
        LD DE,(09900H)
        RET
VDDETAIL:
        LD A,(VI)
        OR A
        LD HL,VDOFF
        JR Z,VDPRINT
        CP 2
        JR NZ,VDVIRT
        LD HL,VDIDE
        CALL PUTS
        LD A,(VI+1)
        CALL DECIMAL
        JR VDLINK
VDVIRT: CP 6
        LD HL,VDHARD
        JR Z,VDPRINT
        LD HL,VDUSB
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
VDOUBLE:CALL PUTS
        CALL KEY
        CP 'D'
        JR Z,VDBL
        CP 'S'
        JP NZ,CFBACK
        XOR A
        RET
VDBL:   LD A,1
        RET
VUNIT:  LD HL,VUNITQ
VREAD:  CALL VDINPUT
        CALL VINPUT
        CALL VNUMBER
        CALL SPACES
        JP NZ,USAGE
        LD A,C
        RET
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
VINPUT: OR A
        JP Z,CFBACK
        LD B,A
        LD HL,INBUF+2
        PUSH BC
        PUSH HL
VCASE:  LD A,(HL)
        CP 'a'
        JR C,VSKIP
        CP 'z'+1
        JR NC,VSKIP
        AND 05FH
        LD (HL),A
VSKIP:  INC HL
        DJNZ VCASE
        POP HL
        POP BC
        JP SPACES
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
        LD HL,VFORM
        CALL PUTS
        JP 0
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
VPARSE: LD DE,VHDOPT
        CALL WORD
        JR NZ,VFOPT2
        CALL VSPACE
        LD A,6
        JR VSETUSB
VFOPT2: LD DE,VUSBOPT
        CALL WORD
        JR NZ,VIDE
        CALL VSPACE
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
        JR VEND
VPAD:   LD A,' '
        LD (DE),A
        INC DE
        DEC C
        JR NZ,VPAD
        JR VEND
VIDE:   LD DE,VOFF
        CALL WORD
        JR NZ,VDISK
        XOR A
        LD (VI),A
        JR VEND
VDISK:  LD DE,VIDEOPT
        CALL WORD
        JP NZ,USAGE
        CALL VSPACE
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
        LD DE,VI+2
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
VBREADY:LD C,25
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
VDIDE:  DB 'IDE0  Fixed slice ',0
VDHARD: DB 'USB0  Virtual hard disk',0
VDUSB:  DB 'USB0  Virtual floppy ',0
VDOFF:  DB '-     Unassigned',0
VSS:    DB 'SS',0
VDS:    DB 'DS',0
VSD:    DB 'SD ',0
VDD:    DB 'DD ',0
VTRK:   DB 'T',0
VSIDES: DB 13,10,'Sides [S] Single  [D] Double: ',0
VDENS:  DB 13,10,'Density [S] Single  [D] Double: ',0
VTRACKS:DB 13,10,'Tracks per side [35, 40, 77, 80]: ',0
VUNITQ: DB 'Physical device [00-15], ENTER returns: ',0
VDWARN: DB 'Clear bindings on this device and apply until cold boot? [Y/N] ',0
VDOK:   DB 'Device changed. Use D to assign a format and letter.',13,10
        DB 'Push ENTER for the updated device list.',0
VNUMTAG:DB '  Device ',0
VOTHER: DB 'Media active on ',0
VDEVICE:DB '[N] IDE0 slice  [V] USB0 floppy  [H] USB0 hard disk  [U] Unassign: ',0
VNUM:   DB 13,10,'IDE0 slice [0-15]: ',0
VSWOPT: DB '/SWAP',0
VTITLE: DB 'Disk drive definitions',13,10
        DB '    Format  Capacity Device and media',13,10,0
VCOL:   DB ':  ',0
VNONE:  DB 'Unassigned',0
VFIX:   DB 'IDE0  Slice ',0
VIMAGE: DB 'USB0  ',0
VEMPTY: DB 'Empty',0
VFOPT:  DB '/FORMATS',0
VSOPT:  DB '/SET',0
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
        DB 'USB0  Virtual disks (select the format before MOUNT)',13,10
        INCLUDE alias-ids.inc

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
VSAVED: DB 'Drive assignments saved. Virtual drives start empty at cold boot.',13,10,'$'
VSBOOT: DB 'Restore A: to the boot slice before saving.',13,10,'$'
VSFAIL: DB 'Drive map write or verification failed.',13,10,'$'
