; Standard menu/CLI above supplies logical drives. Reuse the Banked
; record transfers and the protected destination check for both paths.
DFORMAT:LD HL,DFHEAD
        CALL HEADER
        LD A,2
        JR SINGLE
DCHECK: LD HL,CHEAD
        CALL HEADER
        LD A,1
SINGLE: LD (MODE),A
        LD HL,DFASK
        CALL ASKDRV
        CP 0FFH
        JP Z,DMAIN
        LD (SRC),A
        LD (DST),A
        JR BEGIN
DCOPY:  LD HL,BHEAD
        CALL HEADER
        LD A,3
        LD (MODE),A
        LD HL,SRCASK
        CALL ASKDRV
        CP 0FFH
        JP Z,DMAIN
        LD (SRC),A
        LD HL,DSTASK
        CALL ASKDRV
        CP 0FFH
        JP Z,DMAIN
        LD (DST),A
        LD HL,SRC
        CP (HL)
        JP Z,BAD
BEGIN:  XOR A
        LD (TRACK),A
        LD (SECT),A
        JP READY
RESULT: LD A,(DCMODE)
        OR A
        JP NZ,DONE
        CALL PAUSE
        JP DMAIN
DONE:   JP 0
