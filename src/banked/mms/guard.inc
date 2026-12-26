; One-shot code overlays CCP_DATA and CCP_RAW until the first command.
        LD HL,CCP_STARTUP
        LD (01E81H),HL
        LD DE,MFFCB
        LD C,15
        CALL BDOS
        INC A
        JR Z,MFSTOP
        LD HL,0
MFREAD: PUSH HL
        LD DE,MFFCB
        LD C,20
        CALL BDOS
        POP HL
        OR A
        JR NZ,MFEOF
        LD A,(MFFCB+32)
        CP 64
        JR NC,MFSTOP
        LD DE,0080H
        LD B,128
MFBYTE: LD A,(DE)
        INC DE
        XOR H
        LD H,A
        LD C,8
MFBIT:  ADD HL,HL
        JR NC,MFNEXT
        LD A,H
        XOR 010H
        LD H,A
        LD A,L
        XOR 021H
        LD L,A
MFNEXT: DEC C
        JR NZ,MFBIT
        DJNZ MFBYTE
        JR MFREAD
MFEOF:  DEC A
        JR NZ,MFSTOP
        LD A,(MFFCB+32)
        OR A
        JR Z,MFSTOP
        LD A,H
        OR L
        JR NZ,MFSTOP
        LD HL,0080H+122
        LD DE,MFTAG
        LD B,4
MFMATCH:LD A,(DE)
        CP (HL)
        JR NZ,MFSTOP
        INC HL
        INC DE
        DJNZ MFMATCH
        LD HL,MFCMD
        LD DE,CCP_COUNT
        LD BC,MFEND-MFCMD
        LDIR
        SCF
        RET
MFCMD:  DB MFEND-MFCMD-1,'A0:@CMD@'
MFEND:
MFSTOP: LD DE,MFMSG
        LD C,9
        CALL BDOS
        JP CCP_STARTUP
MFFCB:  DB 1,'@FCB@'
        DS 24,0
MFTAG:  DB '@TAG@'
MFMSG:  DB '@CMD@.COM missing or invalid. MMS unavailable.',13,10,'$'
