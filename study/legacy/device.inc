        PUSH IX
        PUSH HL
        POP IX
; Offset zero holds the channel mask. 1 scenario, 2 attempts,
; 3 accepted bytes, 4 completion polls, 5 pending.
        LD A,(KINDIO)
        CP 080H
        JR Z,WRITE
        LD A,E
        CP 7
        JR Z,POLL
        CP 9
        JR Z,STATUS
        CP 22
        JR Z,DATAIN
        CP 20
        JR Z,TOTAL
        CP 21
        JR Z,TRIES
        CP 10
        JR C,WRITE
        CP 17
        JR NC,WRITE
        LD (IX+1),E
        XOR A
        LD (IX+2),A
        LD (IX+3),A
        LD (IX+4),A
        LD (IX+5),A
        JR RETURN
DATAIN: LD A,(IX+6)
        JR RETURN
TOTAL:  LD A,(IX+3)
        JR RETURN
TRIES:  LD A,(IX+2)
        JR RETURN
STATUS: LD A,(IX+5)
        OR A
        JR NZ,BUSY
        LD A,(IX+1)
        CP 11
        JR Z,BUSY
        CP 15
        JR Z,GONE
        XOR A
        JR RETURN
WRITE:  INC (IX+2)
        LD A,(IX+1)
        CP 15
        JR Z,GONE
        CP 11
        JR Z,BUSY
        CP 12
        JR NZ,ACCEPT
        LD A,(IX+2)
        CP 11
        JR C,BUSY
ACCEPT: LD (IX+6),E
        INC (IX+3)
        LD A,(IX+1)
        CP 13
        JR C,DONE
        LD (IX+5),1
        JR PENDING
POLL:   INC (IX+4)
        LD A,(IX+1)
        CP 14
        JR NZ,LATE
        LD A,(IX+4)
        CP 1
        LD A,5
        JR Z,RETURN
        JR DONE
LATE:   LD A,(IX+4)
        CP 4
        JR C,PENDING
DONE:   LD (IX+5),0
        LD A,3
        JR RETURN
GONE:   LD A,4
        JR RETURN
PENDING:LD A,2
        JR RETURN
BUSY:   LD A,1
RETURN: POP IX
        LD L,A
        LD H,0
        RET
