; Resolve the binding, independent of whether this letter owns the medium.
LFILL:  LD A,(LDLETTER)
        LD (VDRV),A
        LD E,4
        CALL VCALL
        LD A,(VI)
        OR A
        JP Z,LDHOLE
        LD A,(VI+3)
        LD (LDUNIT),A
        XOR A
LVNAME: PUSH AF
        CALL LDPOINTER
        LD DE,VF
        LD B,8
        CALL SAME
        JR Z,LVMATCH
        POP AF
        INC A
        LD HL,DBCOUNT
        CP (HL)
        JR C,LVNAME
        LD A,255
        PUSH AF
LVMATCH:POP AF
        LD (LDFMT),A
        RET
LROWINFO:
        LD A,(VI)
        OR A
        LD HL,LDUNSET
        JP Z,PUTS
        CP 2
        JR NZ,LVUSB
        LD HL,LVNAT
        CALL PUTS
        LD A,(VI+1)
        JP DECIMAL
LVUSB:  LD HL,VIMAGE
        CALL PUTS
        JP LSHOW
LVNAT:  DB 'IDE0  HD512   Native slice ',0
; Use the same sides/density mask and track limit as the BIOS.
LFILTER:
        LD A,(LDUNIT)
        LD (VDRV),A
        CALL VDMASK
        XOR A
        LD (LDTOTAL),A
        LD (LDVEC),A
        LD A,(VI)
        OR A
        RET Z
        JP DBFILTER
LSAVE:  LD A,(LDLETTER)
        LD (VDRV),A
        LD A,(LDREMOVE)
        OR A
        JR Z,LVSET
        XOR A
        LD (VI),A
        JP VREADY
LVSET:  LD A,(LDUNIT)
        CP 16
        JP NC,LDBAD
        LD (VI+10),A
        LD A,(LDFMT)
        LD HL,DBCOUNT
        CP (HL)
        JP NC,LDBAD
        CALL LDPOINTER
        LD DE,VI+2
        LD BC,8
        LDIR
        LD A,1
        LD (VI),A
        JP VBREADY
LPRINT: JP LDPRINT
