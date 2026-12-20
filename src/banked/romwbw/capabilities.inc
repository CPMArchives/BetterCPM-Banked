; This profile has no saved-map writer. Reuse that private space after
; the cold map validator. Both entries are linked relative to SAVEMAP.
SAVEMAP:
        JP CHECKFMT
        JP DESCRIBE
HBUNIT  EQU 0780FH
HBSLICE EQU 0781DH
HBIMAGE EQU 07823H
; A = admitted mapper slot. Return the actual HBIOS unit and slice.
; Only D can be an image. Image numbers must never become native slices.
DESCRIBE:
        PUSH AF
        LD C,A
        LD A,(HBUNIT)
        LD (WINDOW+76),A
        LD A,(HBSLICE)
        ADD A,C
        LD (WINDOW+77),A
        LD A,C
        CALL KIND
        LD (WINDOW+75),A
        POP AF
        RET
KIND:   CP 3
        JR NZ,NATIVE
        LD A,(HBIMAGE)
        ADD A,2
        RET
NATIVE: LD A,2
        RET

; 43h = preflight, 04h = apply. A matching native binding is already
; installed. No caller can change the unit, slice or geometry here.
CHECKFMT:
        CP 043H
        JR Z,CHECK
        CP 4
        LD A,2
        JR NZ,STATUS
CHECK:  LD A,(WINDOW)
        LD HL,SELECTORS
        ADD A,L
        LD L,A
        LD A,(HL)
        CP 16
        JR NC,OFFLINE
        CALL KIND
        CP 2
        LD A,6
        JR NZ,STATUS
        LD A,(HBUNIT)
        LD HL,WINDOW+1
        CP (HL)
        LD A,7
        JR NZ,STATUS
        INC HL
        LD DE,HDID
        LD B,6
COMPARE:
        LD A,(DE)
        CP (HL)
        LD A,5
        JR NZ,STATUS
        INC HL
        INC DE
        DJNZ COMPARE
        XOR A
        JR STATUS
OFFLINE: LD A,1
STATUS: LD L,A
        LD H,0
        LD B,H
        OR A
        RET
HDID:   DB 'HD512 '
        END
