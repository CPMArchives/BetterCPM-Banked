; Read device numbers and format IDs without BDOS 10's warm boot on ^C.
; KEY folds case. Preserve the count and pointer across console polling.
; Direct output also prevents an early ^C from aborting during the prompt.
VDOUT:  PUSH HL
        PUSH BC
        LD E,A
        LD C,6
        CALL 5
        POP BC
        POP HL
        RET
VDINPUT:LD A,(HL)
        OR A
        JR Z,VDSTART
        INC HL
        CALL VDOUT
        JR VDINPUT
VDSTART:
        LD HL,INBUF+2
        LD B,0
VDKEY:  PUSH HL
        PUSH BC
        CALL KEY
        POP BC
        POP HL
        CP 3
        JP Z,CFBACK
        CP 13
        JR Z,VDEND
        CP 8
        JR Z,VDERASE
        CP 127
        JR Z,VDERASE
        CP ' '
        JR C,VDKEY
        LD C,A
        LD A,(INBUF)
        CP B
        JR Z,VDKEY
        LD A,C
        LD (HL),A
        INC HL
        INC B
        CALL VDOUT
        JR VDKEY
VDERASE:LD A,B
        OR A
        JR Z,VDKEY
        DEC B
        DEC HL
        LD A,8
        CALL VDOUT
        LD A,' '
        CALL VDOUT
        LD A,8
        CALL VDOUT
        JR VDKEY
VDEND:  LD A,B
        LD (INBUF+1),A
        CALL CRLF
        LD A,(INBUF+1)
        RET
