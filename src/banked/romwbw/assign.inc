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
        CP LDPROFILES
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
        CP 2
        JR NZ,LVFLOP
        LD A,1
        LD (LDTOTAL),A
        RET
LVFLOP: CP 6
        JR NZ,LVREM
        LD HL,LDVEC+1
        LD A,LDLINEAR
LVADD:  LD (HL),A
        INC HL
        INC A
        CP LDPROFILES
        JR C,LVADD
        LD A,L
        LD (LDTOTAL),A
        RET
LVREM:  CP 5
        RET NZ
        LD HL,LVCAPS
        LD DE,LDVEC
        LD B,1
LVLOOP: LD A,(VI+3)
        AND (HL)
        CP (HL)
        INC HL
        JR NZ,LVSKIP
        LD A,(VI+4)
        CP (HL)
        JR C,LVSKIP
        LD A,B
        LD (DE),A
        INC DE
LVSKIP: INC HL
        INC B
        LD A,B
        CP LDLINEAR
        JR C,LVLOOP
        LD A,E
        LD (LDTOTAL),A
        RET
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
        CP LDPROFILES
        JP NC,LDBAD
        CALL LDPOINTER
        LD DE,VI+2
        LD BC,8
        LDIR
        LD A,1
        LD (VI),A
        JP VBREADY
LPRINT: JP LDPRINT
