; Publish a checked frontend only between commands.
        JP CHECK
        JP READ
ACTIVE: DB 0
READ:   LD A,(ACTIVE)
        OR A
        JP Z,01EB0H
        JP 0298EH
CHECK:  LD A,(CCP_COUNT)
        CP 4
        JR C,PASS
        LD HL,CCP_DATA
        LD DE,KEY
        LD B,4
WORD:   LD A,(DE)
        CP (HL)
        JR NZ,PASS
        INC HL
        INC DE
        DJNZ WORD
        LD A,(CCP_COUNT)
        SUB 4
        JR Z,ERROR
        CP 9
        JR NC,ERROR
        LD B,A
        LD DE,FCB+1
        LD C,8
CHAR:   LD A,(HL)
        CP '0'
        JR C,ERROR
        CP '9'+1
        JR C,VALID
        CP 'A'
        JR C,ERROR
        CP 'Z'+1
        JR NC,ERROR
VALID:  LD (DE),A
        INC HL
        INC DE
        DEC C
        DJNZ CHAR
        LD A,C
        OR A
        JR Z,SELECT
        LD B,A
        LD A,32
PAD:    LD (DE),A
        INC DE
        DJNZ PAD
SELECT: LD HL,FCB+1
        LD DE,DEFAULT
        LD B,8
CMP:    LD A,(DE)
        CP (HL)
        JP NZ,02493H
        INC DE
        INC HL
        DJNZ CMP
        XOR A
        LD (ACTIVE),A
        LD DE,NORMALMSG
        JR SHOW
PASS:   OR A
        RET
ERROR:  LD DE,ERRMSG
SHOW:   LD C,9
        CALL 5
        SCF
        RET
KEY:    DB 'CCP '
DEFAULT: DB 'DEFAULT '
NORMALMSG: DB 'Default CCP',13,10,'$'
ERRMSG: DB 'CCP refused',13,10,'$'
OKMSG:  DB 'CCP active',13,10,'$'
FCB:    DB 1,'        CCP'
        DS 24,0
