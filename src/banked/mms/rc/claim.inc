FW      EQU 0FFF0H
BOUND   EQU 02D3FH
BUF     EQU 0A000H
RAW     EQU 0A200H
CLAIM:  LD C,180
        LD DE,04D53H
        CALL 5
        LD BC,04D4DH
        OR A
        SBC HL,BC
        JP Z,REFUSE
        LD BC,0F8F2H
        CALL FW
        JP NZ,REFUSE
        LD A,D
        CP 080H
        JP NZ,REFUSE
        LD HL,01DCH
        LD IX,LAYOUT
        LD B,6
        CALL VERIFY
        JP NZ,REFUSE
        LD HL,BOUND-1
        LD IX,CHECK
        LD B,10
        CALL VERIFY
        JP NZ,REFUSE
        LD BC,01700H
        CALL FW
        OR D
        OR E
        JP NZ,REFUSE
        LD A,C
        CP 015H
        JP NZ,REFUSE
        LD BC,01A00H
        CALL FW
        OR D
        OR E
        OR L
        OR C
        JP NZ,REFUSE
        LD A,H
        CP 2
        JP NZ,REFUSE
        CP B
        JP NZ,REFUSE
; Only take an initialized, detached unit on this exact storage build.
        LD HL,02348H
        LD IX,RAMCODE
        LD B,8
        CALL CHECKVOL
        JP NZ,WRONG
        LD HL,02347H
        CALL PEEKVOL
        CP 2
        JP NZ,WRONG
        LD HL,07000H
SLOTCHK:CALL PEEKVOL
        CP 3
        JP Z,ASSIGNED
        LD DE,128
        ADD HL,DE
        LD A,H
        CP 078H
        JR NZ,SLOTCHK
; Establish correspondence for every sector before trying the volatile change.
PRE:    CALL READ
        JP NZ,REFUSE
        CALL FETCH
        CALL MATCH
        JP NZ,REFUSE
        LD HL,(SEC)
        LD DE,16
        OR A
        SBC HL,DE
        JR NC,SKIP
        LD HL,BUF
        LD DE,32
        LD B,16
ENTRY:  LD A,(HL)
        CP 0E5H
        JP NZ,FILES
        ADD HL,DE
        DJNZ ENTRY
SKIP:   CALL NEXT
        JR NZ,PRE
; Never carry a previous session's marker into an unmarked interval.
        LD HL,04380H
        LD IX,MARKER
        LD B,16
        CALL CHECKMARK
        JP Z,STALE
        LD E,0
        CALL CHANGE
        JP NZ,UNDO
; Read and write the same sector contents. Both operations must fail.
FENCE:  CALL FETCH
        LD HL,RAW
        LD DE,BUF
        LD BC,512
        LDIR
        CALL READ
        CP 0F7H
        JP NZ,UNDO
        CALL SEEK
        JP NZ,UNDO
        LD BC,01400H
        CALL IO
        CP 0F7H
        JP NZ,UNDO
        CALL NEXT
        JR NZ,FENCE
        CALL MARK
        JP NZ,UNDO
        LD HL,02347H
        LD DE,08E00H
        LD B,0FBH
        CALL FW
        LD HL,02347H
        CALL PEEKVOL
        OR A
        RET Z
UNDO:   LD E,8
        CALL CHANGE
        JR REFUSE
STALE:  LD DE,OLDMARK
        JR REASON
OLDMARK: DB 'Stale marker. $'
ASSIGNED: LD DE,ATTACHED
        JR REASON
WRONG:  LD DE,UNKNOWN
        JR REASON
FILES:  LD DE,NOTEMPTY
REASON: LD C,9
        CALL 5
REFUSE: SCF
        RET
ATTACHED: DB 'MD0 assigned. $'
UNKNOWN: DB 'Storage unverified. $'
NOTEMPTY: DB 'Directory occupied. $'
RAMCODE: DB 1,0,017H,0CDH,0F0H,0FFH,0B2H,0B3H
PEEKVOL:PUSH HL
        LD D,08EH
        LD B,0FAH
        CALL FW
        POP HL
        LD A,E
        RET
CHECKVOL:PUSH BC
        PUSH IX
        CALL PEEKVOL
        POP IX
        POP BC
        CP (IX+0)
        RET NZ
        INC HL
        INC IX
        DJNZ CHECKVOL
        RET
MARK:   LD HL,MARKER
        LD DE,BUF
        LD BC,16
        LDIR
        LD DE,0888EH
        LD HL,16
        CALL SETUP+3
        LD HL,BUF
        LD DE,04380H
        CALL COPY
        LD HL,04380H
        LD IX,MARKER
        LD B,16
        JP CHECKMARK
MARKER: DB 'BCPM-MD0-LEASE01'
CHECKMARK:
        PUSH BC
        PUSH HL
        PUSH IX
        LD D,088H
        LD B,0FAH
        CALL FW
        POP IX
        POP HL
        POP BC
        LD A,E
        CP (IX+0)
        RET NZ
        INC HL
        INC IX
        DJNZ CHECKMARK
        RET
VERIFY: PUSH BC
        PUSH HL
        PUSH IX
        LD D,080H
        LD B,0FAH
        CALL FW
        POP IX
        POP HL
        POP BC
        LD A,E
        CP (IX+0)
        RET NZ
        INC HL
        INC IX
        DJNZ VERIFY
        RET
CHANGE: LD D,080H
        PUSH DE
        LD HL,BOUND
        LD B,0FBH
        CALL FW
        POP DE
        PUSH DE
        LD HL,BOUND
        LD B,0FAH
        CALL FW
        LD A,E
        POP DE
        CP E
        RET
SEEK:   LD HL,(SEC)
        LD DE,08000H
        LD BC,01200H
        JP FW
READ:   CALL SEEK
        RET NZ
        LD BC,01300H
IO:     LD HL,BUF
        LD DE,1
        JP FW
ADDRESS:LD HL,(SEC)
        ADD HL,HL
        ADD HL,HL
        LD A,H
        ADD A,081H
        SRL L
        LD H,L
        LD L,0
        LD (BASE),HL
        RET
FETCH:  CALL ADDRESS
        LD E,A
        LD D,08EH
        CALL SETUP
        LD HL,(BASE)
        LD DE,RAW
COPY:   LD B,0F5H
        JP FW
SETUP:  LD HL,512
        LD B,0F4H
        JP FW
MATCH:  LD HL,BUF
        LD DE,RAW
        LD BC,512
BYTE:   LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DEC BC
        LD A,B
        OR C
        JR NZ,BYTE
        RET
NEXT:   LD HL,(SEC)
        INC HL
        LD A,H
        AND 1
        LD H,A
        LD (SEC),HL
        OR L
        RET
LAYOUT: DB 081H,8,4,12,089H,3
CHECK:  DB 0FEH,8,030H,3,0C6H,081H,0C9H,0F6H,0FFH,0C9H
BASE:   DW 0
SEC:    DW 0
