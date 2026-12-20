; A request and the capability query have separate buffers. A query
; cannot overwrite the proposed unit or format. Fail closed on old BIOSes.
VERIFYFMT:
        LD A,(REQ)
        LD (DEVICE),A
        LD DE,DEVICE
        LD BC,03B5H
        CALL 5
        OR A
        JP NZ,BINDERROR
        LD A,(DEVICE+1)
        CP 255
        JP Z,BINDERROR
        LD A,(DEVICE+75)
        CP 2
        LD DE,LOCKED
        JP NZ,DONE
        LD A,(DEVICE+76)
        LD HL,REQ+1
        CP (HL)
        LD DE,OTHERUNIT
        JP NZ,DONE
        INC HL
        LD DE,NATIVEID
        LD B,6
        CALL SAME
        LD DE,INCOMPAT
        JP NZ,DONE
        RET
BINDERROR:
        LD DE,UNAVAILABLE
        JP DONE
HBNAME: LD A,(REQ+75)
        LD DE,NATIVETXT
        CP 2
        RET Z
        LD DE,MMTXT
        CP 3
        RET Z
        LD DE,IBMTXT
        CP 4
        RET Z
        LD DE,UNASSIGNED
        RET
NATIVEID: DB 'HD512 '
NATIVETXT: DB 'HD512  8 MiB (fixed)$'
MMTXT:  DB 'MMI008 image (fixed)$'
IBMTXT: DB 'IBM 3740 image (read only)$'
INCOMPAT: DB 'Incompatible format. Native RomWBW slices require HD512. No changes made.',13,10,'$'
LOCKED: DB 'Image format is fixed by the mount. No changes made.',13,10,'$'
OTHERUNIT: DB 'Different HBIOS unit. Check CONFIG /SHOW. No changes made.',13,10,'$'
UNAVAILABLE: DB 'Drive unavailable. No changes made.',13,10,'$'
APPLIEDMSG: DB 'Native HD512 already assigned. No changes made.',13,10,'$'
DEVICE: DS 80,0
