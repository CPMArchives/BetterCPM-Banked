; Only the boot device is native in a standalone slice. Validated native
; offsets arrive without the bias used by virtual disks. Keep the raw
; loader and CONFIG in the 128 KiB BANKED.SYS allocation on HD1K.
SLICE:  LD A,(IX+1)
        OR A
        JP NZ,FAIL
        LD HL,(PARAM)
        LD A,H
        CP 64
        JP NC,FAIL
        OR A
        JR NZ,ABOVE
        LD A,L
        CP 32
        JP C,FAIL
        JR ADDR
ABOVE:  CP 1
        JP Z,FAIL
ADDR:   LD DE,(BOOTBASE)
        DEC D
        ADD HL,DE
        LD DE,(BOOTBASE+2)
        JR NC,RESULT
        INC DE
RESULT: LD A,(BOOTUNIT)
        LD B,A
        LD C,5
        RET
