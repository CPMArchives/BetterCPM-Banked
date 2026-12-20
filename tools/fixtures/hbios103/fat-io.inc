; Read-only D profile. HL is the biased IBM sector. The private table
; holds 32 absolute sector addresses, one per 8 KiB FAT cluster.
        DEC H
        LD A,H
        CP 2
        JR NC,INVALID
        LD A,L
        AND 15
        LD C,A
        LD B,0
        SRL H
        RR L
        SRL H
        RR L
        LD A,L
        AND 07CH
        OR 080H
        LD L,A
        LD H,07BH
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        PUSH DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        POP HL
        ADD HL,BC
        JR NC,SEEK
        INC DE
        JR SEEK
; -- control --
; Experimental replacement of private 181/49 in this demo only.
; DE=1 reads a FAT sector to transient shared RAM. DE=2 installs
; a complete map only after the transient has validated the chain.
CHANGE: LD A,(FORMAT)
        CP 2
        JR NZ,REJECT
        LD A,(ONLINE)
        CP 4
        JR C,REJECT
        LD A,(SLICE)
        OR D
        JR NZ,REJECT
        LD A,E
        OR A
        LD A,255
        JR Z,COMMIT
        DEC E
        JR Z,FATREAD
        DEC E
        JR NZ,REJECT
        LD HL,09100H
        LD DE,07B80H
        LD BC,128
        LDIR
        LD DE,1
        LD A,3
COMMIT: LD (IMAGE),DE
        LD (045F3H),A
        XOR A
        LD HL,0
        RET
FATREAD:
        LD HL,09200H
        LD (BUFFER),HL
        LD A,013H
        LD (CMD),A
        LD HL,(09000H)
        LD DE,(09002H)
        CALL SEEK
        LD H,0
        LD L,A
        RET
REJECT: LD HL,1
        LD A,L
        RET
