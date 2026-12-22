; Raw system reads always use the bootstrap slice. Ordinary transfers
; ask the loader-bank service for the selected slice or image LBA.
        LD A,(RAWMODE)
        OR A
        JR NZ,RAWSEL
        LD B,10
        EX DE,HL
        PUSH DE
        PUSH IX
        PUSH IY
        LD IX,(09D4H)
        CALL GATE
        POP IY
        POP IX
        LD A,C
        OR A                    ; unit zero, RAM disk
        JR Z,DIRECT
        CP 5
        JR NZ,DRIVE
DIRECT: POP BC
        JR SELECT
DRIVE:  LD C,L
        POP HL
        CP 2
        JR NZ,INVALID
        JR NATIVE
RAWSEL: LD C,0
; -- seek --
SEEK:   LD A,(UNIT)
        JR SELECT
USBSEEK: LD A,5
SELECT: LD (TARGET),A
        LD C,A
        ; Reuse a clean 512-byte USB read for the other CP/M quarters.
        ; Any other transfer (including FAT access or a write) invalidates it.
        LD A,(CVALID)
        LD B,A
        XOR A
        LD (CVALID),A
        LD (CNEW),A
        LD A,C
        CP 5
        JR NZ,CSEEK
        LD A,(CMD)
        CP 013H
        JR NZ,CSEEK
        PUSH HL
        LD HL,(BUFFER)
        LD A,H
        XOR 0EH
        OR L
        POP HL
        JR NZ,CSEEK
        INC A
        LD (CNEW),A
        LD A,B
        OR A
        JR Z,CMISS
        LD BC,(CLOW)
        LD A,B
        CP H
        JR NZ,CMISS
        LD A,C
        CP L
        JR NZ,CMISS
        LD A,(CHIGH)
        CP E
        JR NZ,CMISS
        XOR A
        JR CFIN
CMISS:  LD (CLOW),HL
        LD A,E
        LD (CHIGH),A
CSEEK:  LD A,(TARGET)
        SET 7,D
; -- init --
REFRESH:CALL 07B20H            ; invalidate allocation vectors on media changes
        LD B,16
        LD D,0
INITONE:PUSH BC
        PUSH DE
        LD E,4
        CALL CHANGE
        POP DE
        POP BC
        INC D
        DJNZ INITONE
        XOR A
        RET
GATE    EQU 0FDCAH
INFO    EQU 09400H
BIND    EQU 09490H
; Private 181/49 ABI uses shared transient scratch only for an explicit
; CONFIG/MOUNT/DUP request. Validate letter, protect boot and preserve IX.
CHANGE: PUSH IX
        PUSH IY
        CALL CONTROL
        POP IY
        POP IX
        LD L,A
        LD H,0
        OR A
        RET
CONTROL: LD A,D
        CP 16
        JP NC,REJECT
        LD A,E
        CP 1
        JP Z,FATREAD
        ; Odd extended requests 19..27. Invalidate the USB read
        ; cache before any direct transfer, including read-back.
        CP 19
        JR C,LOWOP
        CP 28
        JP NC,REJECT
        RRCA
        JP NC,REJECT
        XOR A
        LD (CVALID),A
        JR REQUEST
LOWOP:  CP 13
        JP NC,REJECT
        CP 10
        JP Z,REJECT
REQUEST:LD B,E
        LD C,D
        PUSH BC
        CALL GATE              ; CHANGE already saves IX and IY
        LD A,C
        POP BC
        OR A
        RET NZ
        LD A,B
        CP 4
        JR Z,PUBLISH
        ; 4 published above, 10 rejected. Remaining even operations
        ; (0,2,6,8,12) change media or bindings and require a refresh.
        RRCA
        JP NC,REFRESH
        XOR A
        RET
PUBLISH:
        ; Each letter owns its DPH. Only replace the binding, keeping
        ; the BIOS directory buffer, allocation and checksum pointers.
        LD L,C
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        LD DE,05010H
        ADD HL,DE
        EX DE,HL
        LD A,C
        LD (BIND),A
        LD HL,BIND
        PUSH BC
        LD BC,64
        LDIR
        POP BC
        LD A,C
        LD L,A
        LD H,07BH
        LD A,(INFO)
        LD (HL),A
        LD A,(INFO+1)
        LD DE,16
        ADD HL,DE
        LD (HL),A
        LD A,C
        OR 0F0H
        LD L,A
        LD H,045H
        LD A,(INFO+2)
        OR A
        LD A,255
        JR Z,EMPTY
        LD A,C
EMPTY:  LD (HL),A
SUCCESS:XOR A
        RET
FATREAD:
        LD HL,09200H
        LD (BUFFER),HL
        LD A,013H
        LD (CMD),A
        LD HL,(09000H)
        LD DE,(09002H)
        JP USBSEEK
REJECT: LD A,1
        RET
TARGET: DB 0
RAWMODE: DB 0

CLOW:   DW 0
CHIGH:  DB 0
CNEW:   DB 0
CVALID: DB 0
        END
