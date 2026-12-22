; Private operations 0 and 2. Check pins in the common dispatch before
; replacing the host descriptor. The adapter commits only after validation.
EJECT:  LD A,(IY+0)
        LD (0FE86H),A
        LD A,1
        OUT (163),A
        LD A,(0FE87H)
        OR A
        JP NZ,FAIL
        XOR A
        CALL ACCESS
        LD (IX+2),0
        LD (IX+5),0
        JP OK
INSTALL:CALL RECORD
        LD DE,8
        ADD HL,DE
        LD DE,0FE88H
        LD BC,4
        LDIR
        LD HL,09800H
        LD (0FE84H),HL
        LD A,(IY+0)
        LD (0FE86H),A
        LD A,(097FFH)
        LD (0FE8CH),A
        LD A,2
        OUT (163),A
        LD A,(0FE87H)
        OR A
        JP NZ,FAIL
        LD A,(0FE8CH)
        LD (097FFH),A
        CALL ACCESS
        PUSH IX
        POP DE
        LD HL,5
        ADD HL,DE
        EX DE,HL
        LD HL,09800H
        LD BC,121
        LDIR
        LD (IX+126),0
        LD A,(INDEX)
        INC A
        LD (IX+2),A
        JP OK

; Maintain a hardware mask independently of the BDOS soft R/O bits.
ACCESS: LD (IX+127),A
        PUSH AF
        LD A,(INDEX)
        LD B,A
        LD HL,1
        OR A
        JR Z,BITDONE
ADVBIT: ADD HL,HL
        DJNZ ADVBIT
BITDONE:LD DE,(0FF90H)
        POP AF
        OR A
        JR Z,REMOVE
        LD A,H
        OR D
        LD H,A
        LD A,L
        OR E
        JR MASKEND
REMOVE: LD A,H
        CPL
        AND D
        LD H,A
        LD A,L
        CPL
        AND E
MASKEND:LD L,A
        LD (0FF90H),HL
        RET
